#!/usr/bin/env python3
"""Lint a build plan written as markdown or JSON.

Usage:
    python check_plan.py plan.md
    python check_plan.py plan.json

Markdown layout is in references/plan-template.md. Sections are matched by
keyword: problem, scope (with In scope and Out of scope subsections), architecture,
data, phase (one subsection per phase), risk (one top-level bullet per risk),
question. The JSON layout uses the keys title, problem, scope, architecture,
data_model, phases, risks and open_questions.

Checks: out list present, exit criteria per phase, observable exit criteria,
phase count, duration basis, calendar dates without a duration basis, mitigation
and owner role per risk, open questions, and leftover placeholders.

Exit code is always 0. The report prints OK, WARN and FAIL lines and a score.
Score: OK counts 1, WARN counts 0.5, FAIL counts 0, divided by all checks.
"""
import argparse
import json
import re

DATE_RE = re.compile(
    r"\b(?:19|20)\d{2}-\d{2}-\d{2}\b"
    r"|\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.? \d{1,2},? (?:19|20)\d{2}\b"
    r"|\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* (?:19|20)\d{2}\b"
    r"|\bQ[1-4] (?:19|20)\d{2}\b"
)
BASIS_RE = re.compile(
    r"(?i)\b(basis|based on|estimate[ds]?|sized|reference|weeks?|days?|months?|sprints?)\b"
)
ACTIVITY_RE = re.compile(
    r"(?i)^(build|write|implement|set up|create|design|develop|work on|start|begin|"
    r"continue|research|explore|look into|make)\b"
)
ROLE_RE = re.compile(
    r"(?i)\b(lead|engineer|owner|manager|designer|analyst|security|legal|ops|architect|"
    r"product|qa|sales|support|finance|admin|head|director|officer|sre|developer|"
    r"advisor|compliance|counsel|reviewer|coordinator|specialist)\b"
)
VAGUE_OWNERS = {"team", "everyone", "all", "tbd", "tbc", "someone", "anyone", "n/a", "none", ""}
PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|tbc|todo|lorem|xxx)\b|\[add:")
VAGUE_USER_RE = re.compile(r"(?i)\b(everyone|anyone|people|customers|users)\b")


class Report:
    def __init__(self):
        self.rows = []

    def add(self, status, msg):
        self.rows.append((status, msg))

    def score(self):
        total = len(self.rows)
        if not total:
            return 0
        ok = sum(1 for s, _ in self.rows if s == "OK")
        warn = sum(1 for s, _ in self.rows if s == "WARN")
        return round(100 * (ok + 0.5 * warn) / total)


def field(lines, name):
    """Return the value of a 'Name: value' line, or an empty string."""
    pattern = re.compile(r"(?i)^[-*]?\s*" + name + r"\s*:\s*(.+)$")
    for line in lines:
        m = pattern.match(line.strip())
        if m:
            return m.group(1).strip()
    return ""


def bullets(lines, top_only=False):
    out = []
    for line in lines:
        if top_only:
            m = re.match(r"^[-*]\s+(.*)$", line)
        else:
            m = re.match(r"^\s*[-*]\s+(.*)$", line)
        if m:
            out.append(m.group(1).strip())
    return out


def text_of(lines):
    return " ".join(line.strip() for line in lines if line.strip())


def parse_markdown(text):
    title = ""
    sections = {}
    cur2 = None
    cur3 = None
    for raw in text.splitlines():
        line = raw.rstrip()
        if line.startswith("# ") and not title:
            title = line[2:].strip()
        elif line.startswith("## "):
            cur2 = line[3:].strip()
            sections[cur2] = {"body": [], "subs": []}
            cur3 = None
        elif line.startswith("### ") and cur2 is not None:
            cur3 = [line[4:].strip(), []]
            sections[cur2]["subs"].append(cur3)
        elif cur2 is not None:
            if cur3 is not None:
                cur3[1].append(line)
            else:
                sections[cur2]["body"].append(line)
    return title, sections, text.splitlines()


def find_section(sections, keyword):
    for key, value in sections.items():
        if keyword in key.lower():
            return value
    return None


def parse_phases(subs):
    phases = []
    for name, lines in subs:
        exit_items = []
        in_exit = False
        for line in lines:
            s = line.strip()
            if re.match(r"(?i)^[-*]?\s*exit criteria\s*:?", s):
                in_exit = True
                rest = re.sub(r"(?i)^[-*]?\s*exit criteria\s*:?\s*", "", s)
                if rest:
                    exit_items.append(rest)
                continue
            if in_exit and s:
                m = re.match(r"^[-*]\s+(.*)$", s)
                if m:
                    exit_items.append(m.group(1).strip())
                else:
                    in_exit = False
        phases.append({
            "name": name,
            "duration": field(lines, "duration"),
            "exit": exit_items,
            "raw": "\n".join([name] + lines),
        })
    return phases


def parse_risks(lines):
    blocks = []
    for line in lines:
        if re.match(r"^[-*]\s+", line):
            blocks.append([line])
        elif blocks and line.strip():
            blocks[-1].append(line)
    risks = []
    for block in blocks:
        text = "\n".join(block)
        head = re.sub(r"^[-*]\s+", "", block[0]).split("|")[0].strip()
        head = re.sub(r"(?i)^risk\s*:\s*", "", head)
        mit = re.search(r"(?i)mitigation\s*:\s*([^|\n]+)", text)
        own = re.search(r"(?i)owner\s*:\s*([^|\n]+)", text)
        risks.append({
            "risk": head,
            "mitigation": mit.group(1).strip() if mit else "",
            "owner": own.group(1).strip().rstrip(".") if own else "",
        })
    return risks


def from_markdown(text):
    title, sections, all_lines = parse_markdown(text)
    plan = {"title": title, "lines": all_lines}
    problem = find_section(sections, "problem")
    plan["problem"] = text_of(problem["body"]) if problem else ""
    scope = find_section(sections, "scope")
    plan["scope_in"], plan["scope_out"] = [], []
    if scope:
        for name, lines in scope["subs"]:
            low = name.lower()
            if re.search(r"\bout\b", low):
                plan["scope_out"] += bullets(lines)
            elif re.search(r"\bin\b", low):
                plan["scope_in"] += bullets(lines)
    arch = find_section(sections, "architecture")
    plan["architecture"] = text_of(arch["body"]) if arch else ""
    data = find_section(sections, "data")
    plan["data_model"] = bullets(data["body"]) if data else []
    phases = find_section(sections, "phase")
    plan["phases"] = parse_phases(phases["subs"]) if phases else []
    risks = find_section(sections, "risk")
    plan["risks"] = parse_risks(risks["body"]) if risks else []
    questions = find_section(sections, "question")
    plan["open_questions"] = bullets(questions["body"]) if questions else []
    return plan


def flatten(value):
    if isinstance(value, str):
        return value.split("\n")
    if isinstance(value, list):
        out = []
        for item in value:
            out += flatten(item)
        return out
    if isinstance(value, dict):
        out = []
        for item in value.values():
            out += flatten(item)
        return out
    return []


def from_json(data):
    if not isinstance(data, dict):
        raise ValueError("JSON plan must be an object")
    scope = data.get("scope") or {}
    problem = data.get("problem", "")
    if isinstance(problem, dict):
        problem = " ".join(str(v) for v in problem.values())
    phases = []
    for p in data.get("phases") or []:
        phases.append({
            "name": str(p.get("name", "")),
            "duration": str(p.get("duration", "")),
            "exit": [str(e) for e in p.get("exit_criteria") or []],
            "raw": json.dumps(p, ensure_ascii=False),
        })
    risks = [
        {"risk": str(r.get("risk", "")), "mitigation": str(r.get("mitigation", "")),
         "owner": str(r.get("owner", ""))}
        for r in data.get("risks") or []
    ]
    arch = data.get("architecture", "")
    if isinstance(arch, list):
        arch = " ".join(str(a) for a in arch)
    return {
        "title": str(data.get("title", "")),
        "lines": flatten(data),
        "problem": str(problem),
        "scope_in": [str(x) for x in scope.get("in") or []],
        "scope_out": [str(x) for x in scope.get("out") or []],
        "architecture": str(arch),
        "data_model": [str(x) for x in data.get("data_model") or []],
        "phases": phases,
        "risks": risks,
        "open_questions": [str(x) for x in data.get("open_questions") or []],
    }


def lint(plan, r):
    # Title and problem
    if plan["title"]:
        r.add("OK", "title present")
    else:
        r.add("WARN", "no title; add a plain-words title")

    problem = plan["problem"].strip()
    if not problem:
        r.add("FAIL", "problem and user section is empty")
    elif VAGUE_USER_RE.search(problem):
        r.add("WARN", "problem names a vague audience (everyone, users, people); name one role")
    else:
        r.add("OK", "problem names a user")

    # Scope
    if plan["scope_in"]:
        r.add("OK", f"in scope has {len(plan['scope_in'])} items")
    else:
        r.add("FAIL", "in scope is empty")
    if len(plan["scope_in"]) > 8:
        r.add("WARN", f"in scope has {len(plan['scope_in'])} items; keep to eight or fewer")
    if plan["scope_out"]:
        r.add("OK", f"out of scope has {len(plan['scope_out'])} items")
    else:
        r.add("FAIL", "scope has no out list; add what is excluded")

    # Architecture and data
    if plan["architecture"].strip():
        r.add("OK", "architecture section present")
    else:
        r.add("FAIL", "architecture section is empty")
    if plan["data_model"]:
        r.add("OK", f"data model lists {len(plan['data_model'])} entities")
    else:
        r.add("WARN", "no data model; list entities, keys and owners")

    # Phases
    phases = plan["phases"]
    if not phases:
        r.add("FAIL", "no phases found")
    elif len(phases) < 3 or len(phases) > 6:
        r.add("WARN", f"{len(phases)} phases; aim for three to six")
    else:
        r.add("OK", f"{len(phases)} phases")

    for i, ph in enumerate(phases, 1):
        label = f"phase {i} ({ph['name'] or 'unnamed'})"
        worst, issues = "OK", []

        def note(level, text):
            nonlocal worst
            issues.append(text)
            if level == "FAIL" or (level == "WARN" and worst == "OK"):
                worst = level

        if not ph["exit"]:
            note("FAIL", "no exit criteria")
        else:
            activity = [e for e in ph["exit"] if ACTIVITY_RE.match(e)]
            if activity:
                note("WARN", f"exit criteria read as activities: {activity[0][:60]!r}")
        if DATE_RE.search(ph["raw"]) and not ph["duration"]:
            note("FAIL", "has a calendar date but no duration to base it on")
        if not ph["duration"]:
            note("WARN", "no duration")
        elif not BASIS_RE.search(ph["duration"]):
            note("WARN", "duration has no basis (say how it was estimated)")
        r.add(worst, f"{label}: " + ("; ".join(issues) if issues else "exit criteria and duration present"))

    # Dates outside a phase with a duration basis
    dated = []
    for line in plan["lines"]:
        for m in DATE_RE.finditer(line):
            if not BASIS_RE.search(line):
                dated.append(m.group(0))
    if dated:
        r.add("WARN", f"calendar date(s) with no duration basis on the same line: {', '.join(sorted(set(dated))[:5])}")
    elif any(DATE_RE.search(line) for line in plan["lines"]):
        r.add("OK", "every calendar date sits beside a duration basis")

    # Risks
    risks = plan["risks"]
    if not risks:
        r.add("FAIL", "no risks listed")
    for i, rk in enumerate(risks, 1):
        label = f"risk {i} ({rk['risk'][:50] or 'unnamed'})"
        worst, issues = "OK", []
        if not rk["mitigation"].strip():
            worst = "FAIL"
            issues.append("no mitigation")
        elif PLACEHOLDER_RE.search(rk["mitigation"]):
            worst = "WARN" if worst == "OK" else worst
            issues.append("mitigation contains a placeholder")
        owner = rk["owner"].strip()
        if owner.lower() in VAGUE_OWNERS:
            worst = "FAIL" if owner == "" else ("WARN" if worst == "OK" else worst)
            issues.append("no owner role" if owner == "" else f"owner '{owner}' is not a role")
        elif not ROLE_RE.search(owner):
            worst = "WARN" if worst == "OK" else worst
            issues.append(f"owner '{owner}' does not read as a role; name the role")
        r.add(worst, f"{label}: " + ("; ".join(issues) if issues else "mitigation and owner role present"))

    # Open questions
    if plan["open_questions"]:
        r.add("OK", f"{len(plan['open_questions'])} open questions")
    else:
        r.add("WARN", "no open questions; list what is still unknown, or say why nothing is")

    # Placeholders anywhere in the plan
    hits = [line.strip() for line in plan["lines"] if PLACEHOLDER_RE.search(line)]
    if hits:
        r.add("WARN", f"{len(hits)} placeholder line(s) (TBD, TODO, TBC or [ADD]); resolve or move to open questions")
    else:
        r.add("OK", "no placeholders left")


def main():
    parser = argparse.ArgumentParser(description="Lint a build plan (.md or .json).")
    parser.add_argument("path", help="plan.md or plan.json")
    args = parser.parse_args()
    r = Report()
    try:
        with open(args.path, encoding="utf-8") as fh:
            text = fh.read()
        if args.path.lower().endswith(".json"):
            plan = from_json(json.loads(text))
        else:
            plan = from_markdown(text)
        lint(plan, r)
    except (OSError, ValueError) as exc:
        r.add("FAIL", f"could not read plan: {exc}")
    for status, msg in r.rows:
        print(f"{status:<5} {msg}")
    ok = sum(1 for s, _ in r.rows if s == "OK")
    warn = sum(1 for s, _ in r.rows if s == "WARN")
    fail = sum(1 for s, _ in r.rows if s == "FAIL")
    print(f"\nScore: {r.score()}/100  (OK {ok}, WARN {warn}, FAIL {fail})")


if __name__ == "__main__":
    main()
