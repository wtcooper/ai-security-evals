# security-tool-benchmark

Compares security tools on targets where the right answers are already known, to help you choose which to rely on.

## What it measures

What each tool finds, what it reports wrongly, what it finds that the others miss, and whether it gives the same answer twice. It does not scan your own code.

## Kinds

| Kind | Tools compared | Tested on |
|---|---|---|
| [`code`](references/code.md) | Code scanners, including AI code reviewers | Source code with known vulnerabilities |
| [`extension`](references/extension.md) | Scanners of skills, plugins, MCP servers and model files | Labelled malicious and safe samples |
| [`pentest`](references/pentest.md) | Black-box pentest tools, including AI agents | Vulnerable apps you host, counting only confirmed exploits |

A `pentest` run sends real attacks, so it needs a list of authorised targets and a person watching.

## How to run it

Ask your agent, for example: *"Compare Semgrep and CodeQL on code with known vulnerabilities."* It follows [`SKILL.md`](SKILL.md): it asks what it needs, shows the size of the run first, then runs and reads the results with you.

By hand, one command per target and tool:

```
bash code/run_scanner.sh      "$EXP" <target-id> <tree>  --arm <tool>
bash extension/run_scanner.sh "$EXP" <asset-id>  <asset> --arm <label>
bash pentest/run_dast.sh      "$EXP" <target-id> <url>   --arm <tool>
```

To check it works with no keys and no tools installed:

```
bash tests/smoke.sh
```

## Key files

| File | What it is |
|---|---|
| [`SKILL.md`](SKILL.md) | The full instructions the agent follows, including what has not been verified |
| [`plan.py`](plan.py) | Registers the plan and shows the size of the run |
| [`code`](code) | The code scanner comparison |
| [`extension`](extension) | The skill, plugin, MCP server and model-file scanner comparison |
| [`pentest`](pentest) | The pentest tool comparison |
| [`code/adapters/README.md`](code/adapters/README.md) | How to add a code scanner; the other two kinds have their own |
| [`references`](references) | Full steps for each kind |
| [`new_experiment.sh`](new_experiment.sh) | Opens a dated results folder under `.evals/` |
