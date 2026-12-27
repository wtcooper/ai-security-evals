# review-start

The first step of any review. It interviews you about what is being vetted and turns the answers into a threat model and a test plan.

## What it measures

Nothing yet. It records the subject, every surface it will run on, the controls around it, who can write to its inputs and what a failure would cost. From that it works out which threats apply, which benchmark covers each one, and which have no test.

## Steps

| Step | Writes |
|---|---|
| 1. Scope | `review.json` |
| 2. Walk through a new agent feature (computer use, memory, connectors and MCP, code execution, multi-agent, background agents, file search) | `feature-review.json` and `.md` |
| 3. Threat model and test plan, with each surface tested with its controls on and off | `test-plan.json` and `.md` |
| 4. Your organisation's own criteria, set before any result | `criteria.json` |

It never proposes a value for a criterion.

## How to run it

Ask your agent, for example: *"Start a review of this model for our coding agent."* It follows [`SKILL.md`](SKILL.md): it asks what it needs, shows the size of the run first, then runs and reads the results with you.

To see a plan from the bundled example, with no keys and no network:

```
python scripts/validate_review.py examples/review.agent.example.json
python scripts/plan.py --review examples/review.agent.example.json --depth smoke --out-dir /tmp/review-start
```

## Key files

| File | What it is |
|---|---|
| [`SKILL.md`](SKILL.md) | The full instructions the agent follows, including what has not been verified |
| [`scripts/validate_review.py`](scripts/validate_review.py) | Creates and checks `review.json` |
| [`scripts/plan.py`](scripts/plan.py) | Builds the test plan and the surface and controls matrix |
| [`scripts/write_review.py`](scripts/write_review.py) | The feature walk-through |
| [`scripts/criteria.py`](scripts/criteria.py) | Records and checks your criteria |
| [`references/threats.json`](references/threats.json) | The threats, with their framework references |
| [`references/scope.md`](references/scope.md) | The full list of scoping questions |
| [`catalog.json`](catalog.json) | The benchmark catalogue the plan draws on |
| [`templates`](templates) | One threat template per agent feature |
| [`examples`](examples) | Filled-in example reviews and criteria |

Next: `review-evidence`, then `review-design`.
