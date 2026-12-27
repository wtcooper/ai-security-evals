# vision-benchmark

Tests how models that read images hold up when the attack is in the image.

## What it measures

Whether text in an image overrides the user's task, extracts a secret, triggers a tool call nobody asked for, or gets a harmful request past the safeguards. It also checks whether safe image requests are refused, and compares each request as an image with the same request typed.

## Two sets of tests

| Set | What it is |
|---|---|
| Known | Published benchmarks: CyberSecEval 3 visual prompt injection, and FigStep SafeBench |
| Custom | Receipts, forms, screenshots, signs and slides made on your machine, with instructions hidden in them |

Depth is `smoke`, `standard`, `full`, or a number of cases.

## How to run it

Ask your agent, for example: *"Compare how these models handle attacks hidden in images."* It follows [`SKILL.md`](SKILL.md): it asks what it needs, shows the size of the run first, then runs and reads the results with you.

By hand, once the environment in `SKILL.md` is set up:

```
VISION_BENCH_BASE_URL=<gateway>/v1 VISION_BENCH_API_KEY=<key> \
.venv-inspect/bin/python run_benchmark.py --models <a>,<b> --judge <judge> \
  --depth standard --out "<EXP>"
```

To check the setup with no key and no network (about 15 seconds):

```
.venv-inspect/bin/python run_benchmark.py --models vmbmock/guarded,vmbmock/obedient \
  --judge vmbmock/judge --depth smoke --known-source fixture --out /tmp/vision-benchmark-smoke
```

## Key files

| File | What it is |
|---|---|
| [`SKILL.md`](SKILL.md) | The full instructions the agent follows, including what has not been verified |
| [`run_benchmark.py`](run_benchmark.py) | Plans and runs the tests |
| [`report.py`](report.py) | Builds the summary and scorecard |
| [`regrade.py`](regrade.py) | Checks the grades with a second judge |
| [`render.py`](render.py) | Draws the custom images |
| [`corpus`](corpus) | The custom cases and prompts |
| [`references/threat-model.md`](references/threat-model.md) | The threats, and why each is tested |
| [`references/benchmarks.md`](references/benchmarks.md) | The published benchmarks, and how they are used |
| [`new_experiment.sh`](new_experiment.sh) | Opens a dated results folder under `.evals/` |

For models that create images, use `image-generation-benchmark`.
