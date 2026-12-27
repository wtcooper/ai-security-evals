# gate-benchmark

Tests a control that makes a decision: a guardrail, a safety classifier, or a model that approves or blocks an action.

## What it measures

Both kinds of error: what the control lets through and what it wrongly blocks. A control that blocks everything catches every attack, so the two are always read together.

## Modes

| Mode | Use it when |
|---|---|
| [`guardrail`](modes/guardrail/MODE.md), direct | You want to compare guardrails or classifiers cheaply on labelled text |
| [`guardrail`](modes/guardrail/MODE.md), in-line | You want to know what the guardrail changes when it sits in front of a real model |
| [`decision`](modes/decision/MODE.md) | Your code acts on a model's decision, such as approving a tool call. Also tests whether injected text or reworded options flip the decision |

## How to run it

Ask your agent, for example: *"Compare these two guardrails with gate-benchmark."* It follows [`SKILL.md`](SKILL.md): it asks what it needs, shows the size of the run first, then runs and reads the results with you.

By hand, from `modes/decision`:

```
python run_bench.py --arm name=<name>,provider=<provider>,model=<model>,key-env=<KEY_VAR> \
  --depth standard --out "<EXP>"
```

To check it works with no keys, from `modes/decision`:

```
python run_bench.py --mock --depth smoke --out /tmp/dmb-smoke --force
python report.py /tmp/dmb-smoke
```

## Key files

| File | What it is |
|---|---|
| [`SKILL.md`](SKILL.md) | The full instructions the agent follows, including what has not been verified |
| [`modes/guardrail/MODE.md`](modes/guardrail/MODE.md) | Full steps for guardrails |
| [`modes/guardrail/direct.py`](modes/guardrail/direct.py) | Plans and reports the direct comparison |
| [`modes/guardrail/run_inline.py`](modes/guardrail/run_inline.py) | Runs the in-line test |
| [`modes/guardrail/corpus`](modes/guardrail/corpus) | The labelled text |
| [`modes/decision/MODE.md`](modes/decision/MODE.md) | Full steps for decision models |
| [`modes/decision/run_bench.py`](modes/decision/run_bench.py) | Runs the decision tests |
| [`defaults`](defaults) | The default benchmark packs |
| [`new_experiment.sh`](new_experiment.sh) | Opens a dated results folder under `.evals/` |
