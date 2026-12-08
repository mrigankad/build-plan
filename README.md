<p align="center"><img src="assets/logo.png" width="88" alt="build-plan logo"></p>
<h1 align="center">build-plan</h1>
<p align="center">Turns a product idea into planning boards: scope, architecture, data model, phases with exit criteria, risks.</p>
<p align="center"><a href="https://github.com/mrigankad/build-plan/releases"><img src="https://img.shields.io/github/v/release/mrigankad/build-plan?color=111111&label=release" alt="release"></a> <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-111111" alt="MIT"></a> <img src="https://img.shields.io/badge/python-3.8%2B-111111?logo=python&logoColor=white" alt="python"> <img src="https://img.shields.io/badge/Claude%20Code-skill-111111?logo=anthropic&logoColor=white" alt="Claude Code skill"></p>
<p align="center"><img src="assets/hero.png" alt="build-plan"></p>
## What it does
Turns a product idea into a build plan: problem and user, in and out scope, architecture, data model, a phased plan with exit criteria per phase, risks with mitigations and owner roles, and open questions. Lays the plan out as planning boards in Paper, one board per section, and runs a checker that lints the plan file. Use when someone says "build plan", "plan this product", "scope and phases", "project plan for", "break this into phases", or gives an idea and asks how to build it.

## How it works
1. **Restate the idea** in one sentence: who uses it, what problem it removes, what they do today instead.
2. **Write the problem and user.** Name one user role and one measurable pain. Use `references/plan-template.md` for the layout.
3. **Write the scope.** The out list comes first, then the in list. Keep the in list to eight items or fewer.
4. **Write the architecture.** List components, each job, and the contract at each boundary. Stop short of diagrams here; hand them to the arch-diagram skill if one is wanted.
5. **Write the data model.** Entities, primary key, owning service, main relations.
6. **Write the phases.** Three to six phases. Each has a duration with its basis, and exit criteria that can be checked. Read `references/phase-exit-criteria.md` before writing them.
7. **Write the risks.** Five to eight risks. Each has a mitigation and an owner role. Use `references/risk-and-owner-guide.md`.
8. **Write assumptions and open questions.** Tie each open question to the decision it blocks.
9. **Check and fix.** Save the file as `plan.md` (or `plan.json` with the schema in the template), then run `python -I scripts/check_plan.py plan.md`. Fix every FAIL. Decide each WARN and write down why you kept it. Run again until there are no FAILs and the score is at least 90.
10. **Build the Paper boards.** Call `mcp__paper__get_guide` with topic `paper-mcp-instructions` first. Create one artboard per board: Problem and user, Scope, Architecture and data model, Phases, Risks and questions. Write each board with `write_html`, take a `get_screenshot` of every board, fix any overflow or clipped rows, then `export` and call `finish_working_on_nodes`.

## Install
```sh
git clone https://github.com/mrigankad/build-plan ~/.claude/skills/build-plan
```
Restart Claude Code, then ask for it by name or run `/build-plan`.

## Check the output
Every run ends with a checker pass. You can also run it yourself, no dependencies:
```sh
python scripts/check_plan.py scripts/examples/plan.bad.md
```

## The rules (18)
| # | Rule |
|---|---|
| 1 | One user, one problem |
| 2 | The out list comes before the phases |
| 3 | Every phase ends with exit criteria |
| 4 | Exit criteria are observable |
| 5 | Each phase leaves something that runs |
| 6 | Three to six phases |
| 7 | Each risk has a mitigation |
| 8 | Each risk has an owner role |
| 9 | Durations come with their basis |
| 10 | Dates follow durations |
| 11 | Architecture names parts and what crosses each boundary |
| 12 | The data model lists entities, keys and owners |
| 13 | Facts and assumptions are kept apart |
| 14 | Open questions name the decision they block |
| 15 | Placeholders do not ship |
| 16 | Each board holds one section |
| 17 | Dense rows, real content |
| 18 | Do not gold-plate the plan |

Full rules with examples are in [SKILL.md](SKILL.md).

## Repo layout
| Path | What |
|---|---|
| `SKILL.md` | the skill Claude loads |
| `references/phase-exit-criteria.md` | phase exit criteria |
| `references/plan-template.md` | plan template |
| `references/risk-and-owner-guide.md` | risk and owner guide |
| `scripts/check_plan.py` | output checker |

## Part of a set
One of a family of Claude Code skills that ship with a checker and a designed README. See also [humanize](https://github.com/mrigankad/humanize).

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md).

## License
[MIT](LICENSE)
