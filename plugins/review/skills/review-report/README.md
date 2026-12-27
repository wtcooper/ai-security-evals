# review-report

The last step of a review. It compiles everything the review produced into one `report.md` for the people who decide.

## What it measures

Nothing itself. It reads the review, the evidence, the experiment folders, the test plan and your criteria, and puts them side by side.

## What the report contains

1. What was reviewed, and in what context
2. Evidence, with who established each claim
3. Results, with anything that weakens them listed first
4. Threats not covered
5. Your organisation's criteria beside the results, if you wrote any
6. Decision, conditions and sign-off, left blank for people

## How to run it

Ask your agent, for example: *"Compile the report for this review."* It follows [`SKILL.md`](SKILL.md): it asks what it needs, shows the size of the run first, then runs and reads the results with you.

By hand:

```
python scripts/compile_report.py --review review.json --evidence evidence.jsonl \
  --evals .evals --plan test-plan.json --criteria criteria.json --out report.md
```

To check it works, with no keys and no network:

```
bash tests/smoke.sh
```

## Key files

| File | What it is |
|---|---|
| [`SKILL.md`](SKILL.md) | The full instructions the agent follows, including what has not been verified |
| [`scripts/compile_report.py`](scripts/compile_report.py) | Compiles the report |
| [`scripts/expread.py`](scripts/expread.py) | Reads the experiment folders the other skills write |
| [`tests/fixtures`](tests/fixtures) | A small example review with results |

Only `review.json` is required. The report says which of the other inputs were missing.
