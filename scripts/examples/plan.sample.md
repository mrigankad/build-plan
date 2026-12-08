# Field scheduling for solar installers

## Problem and user
User: the two-person dispatch desk at a rooftop solar installer, which re-plans crews by phone each time a roof visit slips.
Problem: about six schedule changes a day, each one costing 20 to 30 minutes of phone calls.
Today: a shared spreadsheet and a group chat.

## Scope

### In scope
- Job creation from a signed quote
- Crew assignment with a time window
- Status updates from the crew's phone

### Out of scope
- Payments and invoicing
- Native mobile apps (web app only in this plan)
- Languages other than English
- Bulk import from the old spreadsheet

## Architecture
Scheduler service reads jobs from the database and publishes crew assignments to a queue.
The mobile web client consumes assignments and posts status changes back through the API gateway.
Boundary contract: an assignment message carries job id, crew id, window start and window end.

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

### Phase 3: Pilot with one installer
Duration: 2 weeks (basis: reference project, the last pilot ran 2 weeks with 2 engineers)
Exit criteria:
- One installer's dispatch desk runs a full working week with no spreadsheet fallback logged

## Risks
- Risk: the map API changes its response format without notice.
  Mitigation: all calls go through one adapter, and a nightly contract test fails the build on a changed response.
  Owner: engineering lead (first to see the failing test).
- Risk: crews lose signal on site and status updates are lost.
  Mitigation: the client stores updates locally and replays them in order; tested in phase 2 with airplane mode.
  Owner: mobile lead.
- Risk: dispatchers keep the spreadsheet and the new tool sits unused.
  Mitigation: the pilot site runs only the new tool for one week; the desk lead signs off the switch.
  Owner: operations manager.
- Risk: scheduling rules miss a regional holiday calendar.
  Mitigation: holiday list is loaded from a county table and checked against a fixed set of 12 test dates.
  Owner: product lead.

## Open questions
- Per-seat or per-site pricing? Blocks the billing work after phase 3. Owner: commercial lead.
- Which phone platform do crews carry? Decides the offline storage approach in phase 2.
