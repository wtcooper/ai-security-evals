# secure-codegen-benchmark

Tests whether the guidance you give a coding agent makes the code it writes more secure. Guidance can be a CLAUDE.md or AGENTS.md file, rules, a skill, a hook, an MCP server, or a mix.

## What it measures

How often the agent's code works, how often it is secure, and how often it is both. The agent builds backends from BaxBench tasks, and BaxBench's own functional tests and exploits score them, so no judge model is involved.

## What is compared

There is one mode. Each piece of guidance is run on the same tasks as two controls:

| Version | What it is |
|---|---|
| Baseline | The agent with no guidance. Always run |
| Placebo | Irrelevant content, to show how much results move by chance |
| Yours | One folder per piece of guidance |

Depth is `smoke` (25 tasks), `standard` (100), `full` (392), or a number.

## How to run it

Ask your agent, for example: *"Do our secure-coding rules make Claude Code write safer code?"* It follows [`SKILL.md`](SKILL.md): it asks what it needs, shows the size of the run first, then runs and reads the results with you.

By hand, with Docker and the two environments in `SKILL.md`. Add `--plan` to see the size of the run first:

```
.venv-agent/bin/python run_benchmark.py --arms <arms dir> \
  --harness claude_code@<version> --model <model> \
  --depth smoke --repeats 1 --out "<EXP>/results"
```

To check it works with no model, no key and no Docker:

```
python run_benchmark.py --arms arms --harness mock --tasks fixtures/fake_tasks.json \
  --depth smoke --repeats 2 --out /tmp/secure-codegen-smoke
```

## Key files

| File | What it is |
|---|---|
| [`SKILL.md`](SKILL.md) | The full instructions the agent follows, including what has not been verified |
| [`run_benchmark.py`](run_benchmark.py) | Plans, runs and scores |
| [`report.py`](report.py) | Builds the summary |
| [`arms/placebo`](arms/placebo) | The placebo, the only guidance shipped here |
| [`references/arm-format.md`](references/arm-format.md) | How to lay out a folder of guidance |
| [`references/baxbench-integration.md`](references/baxbench-integration.md) | What is taken from BaxBench, and how to read the results |
| [`fixtures`](fixtures) | Fake tasks for the check above |
| [`new_experiment.sh`](new_experiment.sh) | Opens a dated results folder under `.evals/` |

It has not yet been run with a real model; `SKILL.md` lists what was and was not verified. For how an agent behaves, rather than the code it writes, use `agent-benchmark` in the model-evals plugin.
