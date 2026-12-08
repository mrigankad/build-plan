# Risks, mitigations and owners

## Risk categories to check each time

| Category | Typical risk | Usual owner role |
|---|---|---|
| Dependency | A vendor API, library or data feed changes or stops | Engineering lead |
| Data | Migration loses or corrupts rows; data quality is worse than assumed | Data lead |
| Security | Credentials, personal data or access controls are weaker than planned | Security reviewer |
| Compliance | A rule on storage, consent or retention blocks a launch | Compliance officer |
| Field conditions | Connectivity, device, lighting or weather break the flow on site | Operations manager |
| Adoption | Users keep the old process and the new tool sits unused | Product lead |
| Scale | Load at the expected peak is higher than the design can take | Engineering lead |
| People | A key skill has one person; a contractor leaves mid-phase | Delivery manager |
| Commercial | Price or contract terms change the scope | Commercial lead |

Pick five to eight. A plan with twenty risks is a list nobody reads.

## Mitigation patterns

A mitigation changes the likelihood, the impact, or the time to notice. Write which one it changes.

- **Adapter** (impact): wrap the dependency so a change touches one file.
- **Contract test** (notice time): a test that fails the day the dependency changes.
- **Spike with a deadline** (likelihood): a timeboxed test of the riskiest assumption, with a go or no-go at the end of the phase.
- **Fallback path** (impact): a manual or offline route that keeps the work moving.
- **Pilot with a named group** (adoption): three real users for a real week before the rest.
- **Buffer in the duration** (impact on schedule): a stated buffer, with its basis.
- **Second person trained** (people): a named backup for the skill.

Weak mitigations to avoid: "monitor closely", "communicate regularly", "we will be careful", "escalate if needed". Replace each with what is done, by whom, and how it is seen.

## Owner rules

- The owner is a role. Examples: engineering lead, security reviewer, operations manager, product lead, data lead.
- Do not write "team", "everyone", "TBD" or "someone". The checker warns on them.
- Do not write a personal name. Roles outlast people.
- The owner is the role that notices first. Pick the role that sees the signal, not the role that signs the budget, unless they are the same.

## Duration basis

A duration is a claim, so it needs a basis a reader can challenge.

Accepted bases, in order of strength:
1. Sized work: "14 story points sized in planning by the people who will build it, at 3 engineers".
2. Reference project: "similar to the last pilot, which took 5 weeks with 2 engineers".
3. Range with a stated buffer: "4 to 6 weeks, planned at 5, 1 week buffer".

Not accepted: "should take about a month", "feels like", "industry standard". The checker warns when a duration line has no basis words such as basis, based on, estimate, sized or reference.

## Writing the risk line

```markdown
- Risk: one sentence naming the thing that goes wrong.
  Mitigation: what is done, by whom, and how it is seen.
  Owner: role that notices first.
```

Example:

```markdown
- Risk: crews lose signal on site and status updates disappear.
  Mitigation: the mobile client stores updates locally and replays them in order; tested in phase 2 with airplane mode.
  Owner: mobile lead (first to see missing updates in the dashboard).
```
