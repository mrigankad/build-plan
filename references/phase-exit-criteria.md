# Phases and exit criteria

A phase is a block of work that ends in a state you can check. If you cannot write its exit test, the phase is not defined yet.

## Sizing phases

- **Three to six phases.** Fewer hides the risk, more means phases are tasks.
- **Two to six weeks each** for a small team. A phase longer than six weeks usually hides two phases. Split it at the point where the first working path exists.
- **Each phase runs.** The end of every phase is something a user, a tester or a test script can use. Designs and schemas count only when they sit beside working code or a working path.
- **Merge phases that share one exit test.** If two phases are checked by the same script, they are one phase.

## Writing exit criteria

An exit criterion names a state, a number, a person's action and a test set. Four tests:

1. **Could a stranger check it?** Someone who was not in the planning meeting should be able to run it or look at it.
2. **Does it name a number or a threshold?** "Fast" fails. "Under 30 seconds on the test set" passes.
3. **Does it describe a result rather than effort?** "Implement X" is effort. "X returns Y for Z" is a result.
4. **Would it fail if the phase was not done?** A criterion that is always true does not gate anything.

### Good and bad examples

| Phase goal | Bad (activity) | Good (checkable) |
|---|---|---|
| Booking | Implement the booking API | POST /bookings returns 201 for 100 of 100 replayed requests |
| Scheduling | Build the scheduling rules | 50 test jobs schedule with no crew double-booked over five days |
| Mobile | Make the app work offline | Status updates made offline are replayed in order in 20 of 20 airplane-mode runs |
| Data | Design the database | Migration runs on a copy of last month's data with zero rows dropped |
| Security | Review security | Penetration test on the staging environment has no open high findings |
| Pilot | Launch to users | Three named sites run a full week with no manual workaround logged |

### Words to replace

- "implement", "build", "set up", "write", "create" as the main verb: name the result.
- "working", "solid", "good", "fast", "clean": name the number or the test.
- "complete", "done": name what done looks like.

## Phase template

```markdown
### Phase N: short name in plain words
Duration: X weeks (basis: crew size, story points or reference project)
Exit criteria:
- State one, with a number or a test set
- State two, with a number or a test set
```

## Checks a reviewer should run

- Read each exit criterion aloud. If you cannot picture the test, rewrite it.
- Ask which earlier phase it depends on. The dependency should be satisfied by that phase's exit criteria.
- Ask what the phase would look like if it failed on the last day. If the answer is "nothing visible", the criterion is too soft.
