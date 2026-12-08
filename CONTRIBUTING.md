# Contributing

## Changing a check
1. Edit the check in `scripts/check_plan.py`. Keep each check to one status per item: OK, WARN or FAIL.
2. Update the rule in `SKILL.md` and the matching layout note in `references/plan-template.md`.
3. Run the checker on both samples. The sample must still score 100 and the bad one must still fail.

## Adding a layout
Add the new layout to `parse_markdown` or `from_json`. Map it to the same plan dictionary the lint step reads. Do not add a second lint path.

## Testing
```sh
python -I scripts/check_plan.py scripts/examples/plan.sample.md
python -I scripts/check_plan.py scripts/examples/plan.sample.json
python -I scripts/check_plan.py scripts/examples/plan.bad.md
```

## Style
Plain words. No em or en dashes in skill text, examples or the checker's messages. Examples are invented, not taken from a client project, and name no company or person.
