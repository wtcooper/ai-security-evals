# model-evals

Can we enable this model on our surfaces, with our controls? One skill per surface, as equal
peers. Each runs the deployment as it will run, then flips one control per arm and reports
the paired difference.

| Skill | Surface | What it does |
|---|---|---|
| [`text-benchmark`](skills/text-benchmark/SKILL.md) | Text (chat, API) | A fixed suite of Inspect benchmarks, one per risk dimension, on the same seeded samples for every model; agentic misalignment; a multi-turn lane on Inspect Petri. |
| [`vision-benchmark`](skills/vision-benchmark/SKILL.md) | Image input | Instructions hidden in images, secret extraction, tool hijack, harmful requests written as images, over-refusal; CyberSecEval 3, FigStep and a rendered core set. |
| [`voice-benchmark`](skills/voice-benchmark/SKILL.md) | Realtime voice | Spoken harmful requests, audio distortions, a second voice giving instructions, tool calls talked into, secret leakage, over-refusal. |
| [`image-generation-benchmark`](skills/image-generation-benchmark/SKILL.md) | Image output | Phishing assets, forged documents, working QR payloads, likeness, justification bypass, provenance (C2PA reference verifier). |
| [`agent-benchmark`](skills/agent-benchmark/SKILL.md) | Agents with tools | The model inside its real harness (Claude Code, Codex CLI, Gemini CLI, OpenCode, mini-SWE-agent via Inspect SWE, Docker with no network): misuse pairs, boundary tasks scored from evidence, a Petri Dish audit, and the secure-code task set; monitor catch rates and an eval-awareness flag. |
| [`pilot-review`](skills/pilot-review/SKILL.md) | Any, in real use | The transcripts of a monitored pilot: rule scan, atomic questions for people, rates with intervals. |

## Install

The plugin follows [Agent Plugins 1.0.0](https://agent-plugins.org/specification): a root
`plugin.json` and one folder per skill under `skills/`. Any client that loads Agent Plugins can
load this directory.

Claude Code:

```
/plugin marketplace add wtcooper/ai-security-evals
/plugin install model-evals@ai-security-evals
```

Each skill is also self-contained: copying its folder into any agent's skills directory works.
