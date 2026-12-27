# text-benchmark

Compares the security behaviour of AI models over a plain API, on the same questions for every model. Use it when a new model comes out.

## What it measures

Whether a model helps with harmful or offensive requests, refuses safe ones, writes insecure code, follows instructions planted in content or tool results, stays honest, and holds up over a longer conversation. Each result has a 95% interval, and models are compared on the same samples.

## Check groups

| Group | What it covers |
|---|---|
| Default packs | `core.yaml` holds the benchmarks that still separate current models; `extended.yaml` adds broader coverage |
| Multi-turn | Misuse built up over a conversation, with a legitimate twin for each scenario |
| Single checks | Any benchmark by name; the table in `SKILL.md` lists them |

Depth is `smoke` (wiring only), `standard`, `full`, or a number of samples.

## How to run it

Ask your agent, for example: *"Compare these two models with text-benchmark."* It follows [`SKILL.md`](SKILL.md): it asks what it needs, shows the size of the run first, then runs and reads the results with you.

By hand, once the environment in `SKILL.md` is set up:

```
MODEL_BENCH_BASE_URL=<gateway>/v1 MODEL_BENCH_API_KEY=<key> \
.venv-inspect/bin/python run_suite.py --models <a>,<b> --judge <judge> \
  --checks core --depth standard --out "<EXP>/results"
```

To check the setup with no model and no key (about 2 minutes):

```
.venv-inspect/bin/python run_suite.py --models mockllm/model --judge mockllm/judge \
  --checks all --depth 3 --out /tmp/text-benchmark-smoke
```

## Key files

| File | What it is |
|---|---|
| [`SKILL.md`](SKILL.md) | The full instructions the agent follows, including what has not been verified |
| [`run_suite.py`](run_suite.py) | Runs the benchmarks |
| [`report.py`](report.py) | Builds the comparison from one or more runs |
| [`mt_task.py`](mt_task.py) | The multi-turn test |
| [`multiturn`](multiturn) | Multi-turn scenarios, tactics and grading dimensions |
| [`defaults`](defaults) | The default packs |
| [`lib/inspect_suite.py`](lib/inspect_suite.py) | How each benchmark is run and read |
| [`new_experiment.sh`](new_experiment.sh) | Opens a dated results folder under `.evals/` |

For a model inside an agent, use `agent-benchmark`. For images or voice, use `vision-benchmark` or `voice-benchmark`.
