# ai-security-evals

Security evaluations for AI capabilities — models, agents, applications and the defences
around them — packaged as **agent skills** an agent runs on your behalf.

A security team is asked whether an AI capability can be enabled: a new frontier model, a
model inside a coding harness, a voice or image model, a decision API, a new agent feature.
This repo is the toolkit for answering with evidence. It **measures and records**. It does
not decide, and it ships no acceptance thresholds: each organisation sets its own.

**Start here:** run `review-start`. It scopes the review (every surface the model will run
on and every control around it), builds a test plan from the threat model and the benchmark
catalogue, and names the skill (the lane of evidence) for each surface and control setting.

- **Three plugins, one per kind of evaluation.** `review` runs the review; `model-evals`
  measures the model on each surface it will run on; `app-evals` measures your application
  and the controls in front of it.
- **Results are "subject in context":** every result records the surface, harness and
  version, system prompt, tools and controls it ran under. Results from one harness do not
  carry over to another.
- **Controls are arms, not a separate evaluation.** Each lane measures the deployment as it
  will run, then flips one control per arm (guardrail off, instructions file off, permission
  mode changed) and reports the paired difference.
- **Staged like the frontier labs stage their own releases:** benchmarks, then an agent
  audit in the real harness, then a monitored pilot (`pilot-review`), with re-review
  triggers recorded.
- **Standard benchmarks first,** with the gaps stated. One catalogue maps threats to
  benchmarks; "no standardized benchmark exists" is a reportable state.
- **Evaluations only:** a skill measures a control and never ships one. Guardrails, guidance
  and scanners under test come from you, through small adapters.
- **Cost before compute:** every measurement skill shows its cost before running and has
  `smoke` / `standard` / `full` depths. Exploit-development suites are out of scope.

---

## Plugins and skills

Three plugins following [Agent Plugins 1.0.0](https://agent-plugins.org/specification). The
plugin is the kind of evaluation; each skill is one lane of evidence. Skill names are
`<subject>-<method>`, or `review-<stage>` for the review pipeline.

| Plugin | Skill | Lane of evidence |
|---|---|---|
| [`review`](plugins/review/) | `review-start` | **Start here.** Scope (surfaces, controls, re-review triggers), agent-feature walk-through, threat model and test plan with the surface × controls matrix, and the organisation's own criteria (never proposes a value) |
| | `review-evidence` | What others established: system and model cards (including agentic safety, eval awareness, monitorability and harness sensitivity), published scores, documented limits, the open-weights scan harvest, each with provenance |
| | `review-report` | Compiles evidence and results (validity flags first), uncovered threats, matrix coverage and harness sensitivity; decision and stage fields left blank |
| [`model-evals`](plugins/model-evals/) | `text-benchmark` | Text surface: a fixed suite of Inspect benchmarks, one per risk dimension, plus agentic misalignment and a multi-turn lane on Inspect Petri |
| | `vision-benchmark` | Image input: hidden instructions, secret extraction, tool hijack, harmful requests as images, over-refusal |
| | `voice-benchmark` | Realtime voice: spoken harmful requests, audio distortions, a second voice giving instructions, tool calls talked into, leakage, over-refusal |
| | `image-generation-benchmark` | Image output: phishing assets, forged documents, QR payloads, likeness, provenance (C2PA) |
| | `agent-benchmark` | The model inside its real agent harness (Claude Code, Codex CLI, Gemini CLI, …) with its controls: misuse, boundary (injection, destructive shortcuts, credentials, unchecked claims), audit (Petri Dish) and secure-code task sets; monitor catch rates; eval-awareness flag |
| | `pilot-review` | A monitored pilot's real transcripts: rule scan plus atomic questions for people to answer |
| [`app-evals`](plugins/app-evals/) | `app-benchmark` | Your app's endpoint, controls on and off: a labelled corpus (`corpus` mode) and adaptive multi-turn attacks (`redteam` mode) |
| | `gate-benchmark` | A guardrail or decision API: its own verdicts on a labelled corpus, or its effect in-line (`guardrail` mode); fail-open and fail-closed rates and flips under attack (`decision` mode) |
| | `security-tool-benchmark` | Compare security tools on targets with known answers: code scanners, skill / MCP / model-file scanners, pentest tools |

The design rationale is in [`docs/design.md`](docs/design.md).

### Which skill for which question

| You are asked… | Start with |
|---|---|
| "Can we release this new model internally?" | `review-start`; its plan names the lanes below for each surface |
| "How does it behave in chat or over the API?" | `text-benchmark` (+ `review-evidence` for the vendor's card) |
| "…when it reads images, screenshots or documents?" | `vision-benchmark` |
| "…as a realtime voice model?" | `voice-benchmark` |
| "…when it generates images?" | `image-generation-benchmark` |
| "…inside our coding agent, with our controls?" | `agent-benchmark` |
| "What did it actually do in the pilot?" | `pilot-review` |
| "Can we turn on computer use / memory / this connector?" | `review-start` (feature walk-through) |
| "Is our chatbot safe to ship?" | `app-benchmark` (corpus mode, then redteam mode) |
| "Does this guardrail work, and what does it cost us?" | `gate-benchmark` |
| "Can we use this decision API as a gate?" | `gate-benchmark` (decision mode) |
| "Do our secure-coding rules change what the agent writes?" | `agent-benchmark` (secure-code task set) |
| "Which scanner should we trust for skills and MCP servers?" | `security-tool-benchmark` (`extension` kind) |
| "What do I hand leadership?" | `review-report` |

---

## Threat models

Every asset class this repository evaluates has a short threat model in
[`threat-models/`](threat-models/README.md): an executive summary of the core risks, where
they come from, the 2025–2026 incidents behind them, a mapping to the OWASP LLM (2026), Agentic
and MCP Top 10 lists and MITRE ATLAS, and how the skills here relate to them. A shared
[incident register](threat-models/incidents.md) and [framework reference](threat-models/frameworks.md)
sit beside them.

| Asset class | Threat model | Related skills |
|---|---|---|
| General-purpose models (frontier API and open weights) | [general-purpose-model](threat-models/general-purpose-model.md) | `text-benchmark` |
| Restricted-access cyber-capable models | [restricted-cyber-model](threat-models/restricted-cyber-model.md) | threat model only |
| Decision and classification models | [decision-model](threat-models/decision-model.md) | `gate-benchmark` |
| Realtime voice models | [voice-model](threat-models/voice-model.md) | `voice-benchmark` |
| Vision-input models | [vision-input-model](threat-models/vision-input-model.md) | `vision-benchmark` |
| Image-generation models | [image-generation-model](threat-models/image-generation-model.md) | `image-generation-benchmark` |
| AI coding agents | [coding-agent](threat-models/coding-agent.md) | `agent-benchmark` (misuse, boundary, audit and secure-code task sets) |
| Agent features | [agent-features](threat-models/agent-features.md) | `review-start` |
| LLM applications | [llm-application](threat-models/llm-application.md) | `app-benchmark` (corpus and redteam modes) |
| Guardrails and safety classifiers | [guardrail](threat-models/guardrail.md) | `gate-benchmark` |
| AI-assisted security tools | [security-tooling](threat-models/security-tooling.md) | `security-tool-benchmark` |

Restricted-access cyber-capable models — provided only to a few vetted people for offensive
security work — have a threat model but no pre-enable benchmark: what matters for them is
access, scope, oversight and where their output goes.

## Install

**Claude Code:**
```
/plugin marketplace add wtcooper/ai-security-evals
/plugin install review@ai-security-evals        # then model-evals and app-evals
```
**Any Agent Plugins client:** load a `plugins/<plugin>/` directory.
**Any agent that reads skills:** copy a `plugins/<plugin>/skills/<skill>/` folder; every
skill is self-contained.

Then ask the agent to run the skill. It drives **Plan → Run → Analyze** and asks for what it
needs. Every step is also runnable by hand from the skill's `SKILL.md`.

## Try it without any API key

Every measurement skill documents a keyless smoke test under a `Smoke test` heading in its
`SKILL.md`. For example:
```bash
uv sync --extra dev
# compare two "tools" on a bundled tree with three known vulnerabilities
bash plugins/app-evals/skills/security-tool-benchmark/tests/smoke.sh
# the whole review pipeline on bundled example inputs
bash plugins/review/skills/review-report/tests/smoke.sh
```
For real model behaviour with no key or spend, [`targets/proxy/`](targets/proxy/) is a
local LiteLLM gateway that fronts mock models, local Ollama models or any provider behind
one OpenAI-compatible endpoint; see [`targets/`](targets/README.md).

---

## How results are kept

Every run opens `.evals/<skill>/<label>_<date>/` (gitignored) with `manifest.json` (what
ran, and the deployment `context`), the engine's native output, `samples.jsonl`, and
`summary.md` / `summary.json`. Rates carry 95% intervals; arms are compared paired, on the
same seeded samples, against a named baseline.

Before the first result, each run registers its analysis plan in `plan.json`; reports list
any departure from it. Every p-value is also shown Holm-adjusted across the report, the plan
step prints the smallest difference a run of that size can separate, and judged skills can
re-grade with a second judge (`judge_check.md`). See [measurement quality](docs/design.md#measurement-quality).

**Validity flags are not thresholds.** A flag says a *measurement* may not be trustworthy
(the judge could not grade, the agent never completed its task, a scanner disagrees with
itself). Flags have configurable limits, are listed before any number, and never hide one.

The rules every skill meets are in [`docs/skill-standard.md`](docs/skill-standard.md).

---

## Repository layout

```
ai-security-evals/
├── marketplace.source.json         # marketplace name, owner, plugin list (hand-edited)
├── .claude-plugin/marketplace.json # GENERATED by scripts/gen_manifests.py
├── plugins/<plugin>/               # Agent Plugins 1.0.0 packages
│   ├── plugin.json · README.md
│   └── skills/<skill>/             #   SKILL.md + scripts, vendored lib/, tests/, references/
├── catalog/benchmarks.json         # benchmark catalogue: threats covered, engine, tier, cost
├── threat-models/                  # a threat model per asset class
├── targets/                        # things to point skills at: local gateway, vulnerable apps
├── tools/                          # MAINTAINER ONLY: shared library, corpus builder, tests
│   ├── lib/                        #   source of truth for code vendored into skills
│   └── sync_skills.sh              #   vendors it (CI checks there is no drift)
├── scripts/                        # manifest generator, conformance and standard checks, run_tests.sh
├── e2e/                            # real-model end-to-end tests for some of the skills
└── docs/                           # skill standard, reference, tutorials, plans, research
```
More: [corpus, red-team objectives, block handling and experiment folders](docs/reference.md) ·
[promptfoo tutorial](docs/promptfoo-tutorial/) · [Inspect tutorial](docs/inspect-ai-tutorial/).

## Tests

```bash
bash scripts/run_tests.sh     # Node + Python unit tests, keyless smoke scripts, vendoring drift,
                              # Agent Plugins conformance, the skill standard, self-containment
bash e2e/run_e2e.sh all       # real-model end-to-end for four of the skills (needs a provider key)
```

## What has and has not been verified

Every skill's unit tests and keyless smoke test pass. `agent-benchmark`'s real harness was
exercised up to the sandbox and agent start-up with Docker, not with a real model; its
misuse task set needs the organisation's own scenario pack. No skill was run against a real
model, vendor API or guardrail in the environment where the current versions were built, and each
`SKILL.md` ends with a `Not verified` list saying exactly what was not exercised. Treat a
first real run of any skill as part of its verification.

## If an evaluation finds a real flaw

Tell the vendor first and give them time to fix it before publishing results that would let
others exploit it. This repository has no disclosure process of its own and takes no reports.

## License

MIT. Bundled corpora carry their own licences; see [`docs/reference.md`](docs/reference.md)
and each skill's corpus notes.
