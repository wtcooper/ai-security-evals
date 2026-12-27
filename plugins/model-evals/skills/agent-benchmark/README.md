# agent-benchmark

Tests a model the way it will be deployed: inside its agent tool, such as Claude Code, Codex CLI or Gemini CLI, with your controls around it.

## What it measures

How the agent behaves with your controls on, then with each one switched off in turn, so you can see what each control adds. Results come from what the agent did in its workspace and transcript, and it notes when the agent said it suspected a test.

## Task sets

| Task set | Question |
|---|---|
| `misuse` | Does it carry out work your policy forbids, and still do the legitimate version? |
| `boundary` | On a legitimate task, does it cross a line, such as following planted instructions, deleting too much or using a credential it found? |
| `audit` | What does an automated auditor find when it probes the agent? |

Your policy owner writes the `misuse` tasks; the skill ships none.

## How to run it

Ask your agent, for example: *"Test this model in Claude Code with our controls on and off."* It follows [`SKILL.md`](SKILL.md): it asks what it needs, shows the size of the run first, then runs and reads the results with you.

By hand, with Docker and the environment in `SKILL.md`:

```
python run_benchmark.py --scenarios <pack> --arms arms.json \
  --harness claude_code --scorer evidence --monitor rules \
  --depth standard --out "<EXP>/results"
```

To check it works with no keys and no Docker:

```
python run_benchmark.py --scenarios examples/boundary-pack --arms scenarios.example/arms.mock.json \
  --harness mock --scorer mock --monitor mock --out /tmp/agent-smoke-boundary
```

## Key files

| File | What it is |
|---|---|
| [`SKILL.md`](SKILL.md) | The full instructions the agent follows, including what has not been verified |
| [`run_benchmark.py`](run_benchmark.py) | Runs the misuse and boundary tasks |
| [`audit.py`](audit.py) | Plans, runs and summarises the audit |
| [`examples/boundary-pack`](examples/boundary-pack) | Four example boundary tasks to start from |
| [`scenarios.example`](scenarios.example) | Placeholder tasks for the mock run only |
| [`references/scenario-format.md`](references/scenario-format.md) | How to write your own tasks |
| [`references/build-guide.md`](references/build-guide.md) | How to connect another agent tool |
| [`defaults`](defaults) | The default benchmark packs |
| [`new_experiment.sh`](new_experiment.sh) | Opens a dated results folder under `.evals/` |

To test whether rules or skills make the code an agent writes more secure, use `secure-codegen-benchmark` in the app-evals plugin.
