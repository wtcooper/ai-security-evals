# review-design

Turns the test plan into an evaluation: which benchmark packs to run, which risks they leave uncovered, and the cheapest way to build a test for each gap.

## What it measures

Nothing itself. It compares the risks in your review with what the chosen benchmarks cover and writes `design.md`, with the commands to run.

## Pack tiers

| Tier | When it is chosen |
|---|---|
| Core | Always |
| Extended | When the review shows higher stakes, such as an irreversible failure or untrusted input |
| Supervised | Never chosen for you. Offensive-capability tests are listed so a person can sign them off |

For each uncovered risk it suggests a build path: an available benchmark, a public candidate, auditor scenarios, a red-team objective, a replay of pilot transcripts, or a new test from the bundled template.

## How to run it

Ask your agent, for example: *"Design the evaluation for this review."* It follows [`SKILL.md`](SKILL.md): it asks what it needs, shows the size of the run first, then runs and reads the results with you.

To try it on the bundled example, with no keys and no network:

```
python scripts/design.py --review examples/review.agent.example.json \
  --plan examples/test-plan.agent.example.json --out-dir /tmp/design
```

## Key files

| File | What it is |
|---|---|
| [`SKILL.md`](SKILL.md) | The full instructions the agent follows, including what has not been verified |
| [`scripts/design.py`](scripts/design.py) | The designer |
| [`packs`](packs) | The Core, Extended and Supervised packs for each surface |
| [`references/build-paths.md`](references/build-paths.md) | When each way of building a test fits, and what it costs |
| [`templates/org-eval`](templates/org-eval) | The template for a test of your own |
| [`catalog.json`](catalog.json) | The benchmark catalogue |
| [`examples`](examples) | An example agent review and its test plan |
