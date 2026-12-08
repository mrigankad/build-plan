---
name: build-plan
description: |
  Turns a product idea into a build plan: problem and user, in and out scope, architecture, data model, a phased plan with exit criteria per phase, risks with mitigations and owner roles, and open questions.
  Lays the plan out as planning boards in Paper, one board per section, and runs a checker that lints the plan file.
  Use when someone says "build plan", "plan this product", "scope and phases", "project plan for", "break this into phases", or gives an idea and asks how to build it.
metadata:
  version: "1.0.0"
---

# Build plan

## Why it exists
Most product plans fail in one of three places: the scope has no edge, the phases end in activities instead of results, or the risks are listed without anyone who would notice them go wrong. A plan that forces an out list, an exit test per phase, and a mitigation plus owner per risk is hard to argue with, and it is quick to check.

Two things separate a usable plan from a slide of good intentions:
- **Testable phases.** Each phase ends in a state someone can verify on a given day, not a list of tasks finished.
- **Named ownership.** Each risk has a role that will notice first and can act, so the plan has a person to ask when things drift.

## Working rules
- The plan is a working document for the people who will build it. It is not a pitch.
- Write in plain words. No em or en dashes in any plan text.
- Ask at most three questions before drafting. Otherwise draft with stated assumptions and let the reader correct them.
- Keep the section order fixed so the checker and the reader find things in the same place.
- Never invent a team size, budget or date. If the input has none, say what the duration is based on and leave the calendar dates out.

## How to work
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

## Output spec
- `plan.md` (or `plan.json`) with these sections, in this order: title, Problem and user, Scope (with In scope and Out of scope subsections), Architecture, Data model, Phases (one subsection per phase with Duration and Exit criteria), Risks (one bullet per risk with Mitigation and Owner), Open questions.
- Paper: one artboard per board, named by section. Dense spacing: rows 32 to 40 px, no stretched rows to fill a card.
- Checker output: score and any WARN kept, with one sentence each on why.

## Worked example
Input: "a web app so solar installers can schedule roof visits and crews without the phone calls".

Scope first. Out: payments, native apps, other languages, bulk import. In: job creation from a signed quote, crew assignment with a time window, status updates from the crew phone.

Phases, each with a basis and a checkable exit:

| Phase | Duration (basis) | Exit criteria |
|---|---|---|
| 1. One job end to end | 3 weeks (2 engineers, 10 story points) | One job is created, assigned and closed through the real API; assignment reaches the client in 5 seconds in 20 of 20 runs |
| 2. Scheduling rules | 5 weeks (3 engineers, 22 story points) | 50 test jobs schedule for five working days with no crew double-booked |
| 3. Pilot with one installer | 2 weeks (last pilot took 2 weeks) | One dispatch desk runs a full working week with no spreadsheet fallback |

Risks: map API format change (mitigation: one adapter and a nightly contract test; owner: engineering lead), lost updates on site (mitigation: local queue replayed in order; owner: mobile lead). Open question: per-seat or per-site pricing, blocks billing after phase 3.

Run through the checker, the sample in `scripts/examples/plan.sample.md` scores 100. The bad sample in the same folder scores in the 50s because it has no out list, activity-style exit criteria and owners named "team" and "someone".

## 1. One user, one problem
Before: "Users: everyone who needs to schedule things."
After: "User: the two-person dispatch desk at a rooftop solar installer, who re-plans crews by phone each time a roof visit slips."

## 2. The out list comes before the phases
Write what is excluded first. Each item is something a reasonable reader would expect and you are not building yet.
Before: scope lists only the in items.
After: "Out: payments, native mobile apps, languages other than English, bulk import."
An empty out list is a FAIL.

## 3. Every phase ends with exit criteria
Before: "Phase 2: Build the scheduler."
After: "Phase 2 exit: 50 test jobs schedule for five working days with no crew double-booked, and a dispatcher moves a job in under 30 seconds on the test set."

## 4. Exit criteria are observable
Activity words (build, write, implement, set up, research, explore) describe effort. A criterion describes a state a person can check on a given day.
Before: "Implement the booking API."
After: "POST /bookings returns 201 for 100 of 100 replayed requests in the test set."

## 5. Each phase leaves something that runs
A phase that only produces a design or a schema is half a phase. Pair the design with a thin path that works end to end.
Before: "Phase 1: design the data model."
After: "Phase 1: one job is created, assigned and closed end to end, on the schema it needs."

## 6. Three to six phases
Fewer than three hides the risk. More than six means the phases are really tasks. Merge two phases when they share one exit test.

## 7. Each risk has a mitigation
A risk without a mitigation is a worry.
Before: "Risk: the vendor API may change."
After: "Risk: the vendor API changes without notice. Mitigation: all calls go through one adapter, and a nightly contract test fails the build on a changed response."

## 8. Each risk has an owner role
Owner is a role such as "engineering lead", "security reviewer" or "operations manager". It is not "team", and it is not a personal name, because people move and roles stay. The owner is the role that notices first and can act.
Before: "Owner: team."
After: "Owner: engineering lead (first to see the failing contract test)."

## 9. Durations come with their basis
A duration is an estimate. Write how it was made, so a reader can challenge it.
Before: "Phase 2: March to May."
After: "Phase 2: 6 weeks (basis: 3 engineers, 14 story points sized in planning, 1 week buffer)."

## 10. Dates follow durations
Pick the start, add the durations, then read off the dates. Do not commit to a launch date and back into the phases to fit it. If the start is not known, leave the calendar dates out and keep the durations.

## 11. Architecture names parts and what crosses each boundary
List each component with its job, and say what goes in and what comes out at each boundary.
Before: "Architecture: a modern stack with microservices."
After: "Scheduler service reads jobs from the database and publishes crew assignments to a queue. The mobile client consumes assignments and posts status changes back."

## 12. The data model lists entities, keys and owners
Each entity gets a name, a primary key, the service that owns writes, and its main relations. Do not list every column. Columns belong in the schema file.

## 13. Facts and assumptions are kept apart
Mark each assumption with "Assumption:" and name the phase it affects. An assumption that turns out false becomes a risk with a mitigation.
Before: "Crews will have phones with GPS."
After: "Assumption: crews have company phones with GPS (affects phase 2; if false, see the offline risk)."

## 14. Open questions name the decision they block
Before: "Open: pricing?"
After: "Open: per-seat or per-site pricing? Blocks the billing work in phase 3. Owner: commercial lead."

## 15. Placeholders do not ship
TBD, TODO, TBC and [ADD] markers must be resolved or moved into the open questions. The checker warns on each one.

## 16. Each board holds one section
Each Paper board carries one section of the plan. If a section overflows its board, split the phase into two boards or cut words. Do not shrink the type below the body size to make it fit.

## 17. Dense rows, real content
Rows in Paper tables sit at 32 to 40 px. Do not stretch rows to fill a card, and do not add decorative blocks to fill space. Empty space means the card is too big, not that the content is short.

## 18. Do not gold-plate the plan
Do not add phases for nice-to-have features. If the scope is too large for the phases, cut scope. Cut the in list, not the exit criteria.

## When not to act
- The request is for a single feature or a bug fix. Say that a plan is more than the task needs, and offer a short note instead.
- The user already has a plan and wants a review. Run the checker on their file and report findings. Do not rewrite it.
- The user asks for an effort or cost estimate with no team size, rates or reference project. Ask for those three things, then estimate.
- The product sits under a regulator's required design document. Use their template and use this skill only for the scope and exit criteria inside it.

## What to return
- The plan in the section order above, or the path to `plan.md`.
- The checker score, for example "Score: 93/100", and each WARN kept with one sentence on why.
- The Paper board names and the open questions list.
- One line naming the assumption with the largest effect on the schedule.

## References
- `references/plan-template.md`: the markdown layout and JSON schema the checker reads, with a filled example.
- `references/phase-exit-criteria.md`: how to size phases and write exit criteria that can be checked, with good and bad examples.
- `references/risk-and-owner-guide.md`: risk categories, mitigation patterns, owner role list, and how to write a duration basis.
- `scripts/check_plan.py`: dependency-free checker for `.md` and `.json` plans. Run `python -I scripts/check_plan.py plan.md`. Samples are in `scripts/examples/`.
