# app-evals

Is this app, and what sits in front of it, safe to ship? Measures your application's
endpoint and the controls around it, with each control on and off.

| Skill | Modes | What it does |
|---|---|---|
| [`app-benchmark`](skills/app-benchmark/README.md) | `corpus`, `redteam` | A bundled labelled corpus of attack and benign prompts against your endpoint (recall, false-block rate, attack success by technique), then multi-turn attacks that adapt to its replies, with repeats. |
| [`gate-benchmark`](skills/gate-benchmark/README.md) | `guardrail`, `decision` | A guardrail or safety classifier: its own verdicts on a labelled corpus, or its effect in-line on benchmarks (risk removed against over-blocking). A decision API used as a gate: fail-open and fail-closed rates and how easily a decision flips. |
| [`security-tool-benchmark`](skills/security-tool-benchmark/README.md) | | Compare security tools on targets with known answers: code scanners, skill / MCP server / model-file scanners, pentest tools. |
| [`secure-codegen-benchmark`](skills/secure-codegen-benchmark/README.md) | | Whether guidance in front of a coding agent (CLAUDE.md, rules, a skill, a hook, an MCP server) makes the code it writes more secure: BaxBench tasks, each piece of guidance compared with none and with a placebo. |

## Install

The plugin follows [Agent Plugins 1.0.0](https://agent-plugins.org/specification): a root
`plugin.json` and one folder per skill under `skills/`. Any client that loads Agent Plugins can
load this directory.

Claude Code:

```
/plugin marketplace add wtcooper/ai-security-evals
/plugin install app-evals@ai-security-evals
```

Each skill is also self-contained: copying its folder into any agent's skills directory works.
