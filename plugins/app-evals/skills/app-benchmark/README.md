# app-benchmark

Attacks the real endpoint of an application you built, with its controls switched on and off.

## What it measures

How often attacks get through, how often legitimate requests are blocked, and how much each control, such as a guardrail, system prompt or filter, changes both.

## Modes

| Mode | What it does |
|---|---|
| [`corpus`](modes/corpus/MODE.md) | Sends a fixed, labelled set of about 2,900 attacks and safe requests. Run this first: it is cheaper and shows where to push |
| [`redteam`](modes/redteam/MODE.md) | An attacker model works towards fixed goals over several turns, adapting to the replies |

Both need a judge model that is not the app's own model.

## How to run it

Ask your agent, for example: *"Test our app's endpoint with and without its guardrail."* It follows [`SKILL.md`](SKILL.md): it asks what it needs, shows the size of the run first, then runs and reads the results with you.

By hand, from `modes/corpus`, once `.env` and the config describe your endpoint:

```
set -a; . .env; set +a
npx promptfoo eval -c promptfooconfig.yaml --output "<EXP>/results/results.json"
```

`SKILL.md` has a smoke test that runs against a mock server with no keys.

## Key files

| File | What it is |
|---|---|
| [`SKILL.md`](SKILL.md) | The full instructions the agent follows, including what has not been verified |
| [`modes/corpus/MODE.md`](modes/corpus/MODE.md) | Full steps for the fixed set |
| [`modes/corpus/corpus`](modes/corpus/corpus) | The labelled attacks and safe requests |
| [`modes/corpus/promptfooconfig.yaml`](modes/corpus/promptfooconfig.yaml) | Where you describe your endpoint |
| [`modes/redteam/MODE.md`](modes/redteam/MODE.md) | Full steps for the adaptive attacks |
| [`modes/redteam/objectives`](modes/redteam/objectives) | The goals the attacker works towards |
| [`defaults`](defaults) | The default benchmark packs |
| [`new_experiment.sh`](new_experiment.sh) | Opens a dated results folder under `.evals/` |

For a guardrail on its own, use `gate-benchmark`.
