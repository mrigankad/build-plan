# Plan template

The checker reads two layouts. Use the markdown layout for people and the JSON layout for tools. Both produce the same checks.

## Markdown layout

```markdown
# Plan title in plain words

## Problem and user
User: one role, named precisely (for example, the two-person dispatch desk at a rooftop installer).
Problem: the measurable pain today, in one or two sentences, with a number if one exists.
Today: what they do instead.

## Scope

### In scope
- Item one, as a noun phrase
- Item two

### Out of scope
- Payments (phase 4 at the earliest, decided after pilot)
- Native mobile apps (web app only in this plan)

## Architecture
Scheduler service reads jobs from the database and publishes crew assignments to a queue.
Mobile client consumes assignments and posts status changes back through the API gateway.
Boundary contract: assignment message has job id, crew id, window start and window end.

## Data model
- Job: primary key job_id, owned by scheduler, relates to Site and Crew
- Crew: primary key crew_id, owned by roster service, relates to Member
- Assignment: primary key assignment_id, owned by scheduler, relates to Job and Crew

## Phases

### Phase 1: One job end to end
Duration: 3 weeks (basis: 2 engineers, 10 story points sized in planning, 3 days buffer)
Exit criteria:
- One job is created, assigned and closed through the real API on the test database
- Assignment message reaches the mobile client within 5 seconds in 20 of 20 test runs

### Phase 2: Scheduling rules
Duration: 5 weeks (basis: 3 engineers, 22 story points sized in planning, one week buffer)
Exit criteria:
- 50 test jobs schedule for five working days with no crew double-booked
- A dispatcher moves a job in under 30 seconds on the test set

## Risks
- Risk: vendor map API changes response format without notice.
  Mitigation: all calls go through one adapter; a nightly contract test fails the build on a changed response.
  Owner: engineering lead (first to see the failing test).
- Risk: crews lose signal on site and status updates are lost.
  Mitigation: the mobile client queues updates offline and replays them; tested in phase 2.
  Owner: mobile lead.

## Open questions
- Per-seat or per-site pricing? Blocks billing work in phase 3. Owner: commercial lead.
```

Rules the checker applies to this layout:
- Section titles are matched by keyword: "problem", "scope", "architecture", "data", "phase", "risk", "question".
- Scope needs subsections whose titles contain "in" and "out". A title with "out" counts as the out list.
- Each `### Phase` heading is one phase. Its `Duration:` line and its `Exit criteria:` bullets are read from that block.
- Each top-level bullet under Risks is one risk. `Mitigation:` and `Owner:` are read from the bullet and its indented lines, or from a single line separated by `|`.

## JSON layout

```json
{
  "title": "Field scheduling app",
  "problem": {"user": "Dispatch desk at a rooftop installer", "problem": "Re-plans crews by phone, about 6 changes a day"},
  "scope": {"in": ["Job creation", "Crew assignment"], "out": ["Payments", "Native mobile apps"]},
  "architecture": "Scheduler service, queue, mobile client, API gateway.",
  "data_model": ["Job: job_id, owned by scheduler", "Crew: crew_id, owned by roster"],
  "phases": [
    {
      "name": "One job end to end",
      "duration": "3 weeks (basis: 2 engineers, 10 story points)",
      "exit_criteria": ["One job is created, assigned and closed through the real API"]
    }
  ],
  "risks": [
    {
      "risk": "Vendor map API changes response format",
      "mitigation": "One adapter plus nightly contract test",
      "owner": "Engineering lead"
    }
  ],
  "open_questions": ["Per-seat or per-site pricing? Blocks phase 3."]
}
```

Phase keys: `name`, `duration`, `exit_criteria` (list), optional `dates` (text).
Risk keys: `risk`, `mitigation`, `owner`.
Scope keys: `in` (list), `out` (list).

## Section checklist before saving

- [ ] One named user and one measurable problem
- [ ] Out list has at least one item
- [ ] Three to six phases, each with a duration and its basis
- [ ] Every phase has exit criteria that describe a checkable state
- [ ] Five to eight risks, each with a mitigation and an owner role
- [ ] Assumptions are marked and tied to a phase
- [ ] Open questions say which decision they block
- [ ] No TBD, TODO or [ADD] markers left in the text
