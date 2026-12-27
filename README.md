# ai-security-evals

**Site:** [wtcooper.github.io/ai-security-evals](https://wtcooper.github.io/ai-security-evals/)

A starting point for an enterprise that has to vet AI models, agents and applications before
it turns them on. It gives you **runnable defaults** (curated, non-saturated benchmark packs
per surface, on [Inspect AI](https://inspect.aisi.org.uk/)), **scaffolding to build your own
evals** for the risks no public benchmark covers, and **opinionated guidance** drawn from how
the frontier labs evaluate their own models. It **measures and records**; it ships no
acceptance thresholds, because the deploying organisation owns the decision.

**Public benchmarks narrow the field; your own evals decide.** Whether you ship a product on a
model (product evals) or vet models directly for your organisation (model evals), the default
packs are a screen, and the decision rests on evals built from your own tasks, data and
policy, with their traces read by a person. See
[docs/benchmarks-and-your-evals.md](docs/benchmarks-and-your-evals.md).

## Why public benchmarks are not enough

- **Saturation.** As of December 2026 plain refusal sets, static prompt-injection sets and
  agentic misalignment score at or near the ceiling for every frontier model. They catch a
  broken setup; they do not tell good from bad.
- **Eval awareness.** Models increasingly recognise test items, and safety scores rise when
  they do. Items written from your own tickets, tools and sessions look like work.
- **Disagreement.** Agent-safety benchmarks rank the same models differently, so one public
  number is never the answer.
- **The benchmark can be wrong.** Graders reject correct work and accept wrong work, answer
  keys are wrong, tasks are impossible, agents find the answer key, and limits or averaging
  hide what happened. A short look at the traces usually shows it
  ([Husain and Saha, December 2026](https://hamel.dev/blog/posts/benchmarks/index.html)).
- **Your policy is not theirs.** A public set encodes someone else's line, someone else's
  harness and someone else's grader.

So use public scores to narrow options, read the traces of every benchmark you run before
trusting its number, and decide on your own evals: **product evals** if you ship an
application or agent on a model, **model evals** written from your own task mix and policy if
you vet models directly. How, and what to read first, is in
[docs/benchmarks-and-your-evals.md](docs/benchmarks-and-your-evals.md). The saturation
evidence, with dates and links, is in
[docs/research/how-labs-evaluate.md](docs/research/how-labs-evaluate.md). The repo does not
reinvent the harness: runs are Inspect tasks and logs, so anything Inspect can drive (models,
agents in sandboxes, custom providers) fits.

## How frontier labs vet models, and what this repo borrows

Before a release, the larger labs follow much the same process: a published framework with
risk domains (chemical and biological, cyber, AI R&D, loss of control) and capability
thresholds; cheap screening, then deeper tests when it trips; capability measured with
safeguards off and the safeguards tested separately; a cyber ladder from knowledge questions
through CTFs to real-vulnerability and end-to-end scenarios; human and automated
red-teaming; alignment and agentic-safety audits; outside testers such as UK AISI, US CAISI,
METR and Apollo; and a system card recording the decision. Smaller and open-weight
providers publish much less.

This repo copies the parts that fit an enterprise's question ("is *this deployment*
acceptable to us?"): per-surface packs as tiers of screening, controls on and off as paired
arms, adaptive red-teaming, agent boundary and audit tests, eval-awareness flags, vendor
cards read as evidence, and the measurement rules from Anthropic's November 2026
[*Building strong safety evaluations*](https://www.anthropic.com/research/building-strong-safety-evaluations).
It leaves out thresholds and organises by surface, not risk domain.

| Read | For |
|---|---|
| [Overview and comparison](docs/frontier-vetting/README.md) | The common pattern, a side-by-side table, the mapping to this repo, and gaps |
| [Anthropic](docs/frontier-vetting/anthropic.md) · [OpenAI](docs/frontier-vetting/openai.md) · [Google DeepMind](docs/frontier-vetting/google-deepmind.md) · [Meta](docs/frontier-vetting/meta.md) · [xAI](docs/frontier-vetting/xai.md) · [Microsoft](docs/frontier-vetting/microsoft.md) · [Amazon](docs/frontier-vetting/amazon.md) | Each lab's framework, latest card, cyber evaluations, red-teaming and outside testers |
| [Mistral, Cohere, NVIDIA, DeepSeek, Qwen](docs/frontier-vetting/other-providers.md) | Providers that publish less, and what that means for a review |
| [Government and third-party evaluators](docs/frontier-vetting/third-party-evaluators.md) | UK AISI, CAISI, METR, Apollo, Irregular, Gray Swan, Frontier Model Forum, EU Code of Practice |
| [Anthropic on building evaluations](docs/frontier-vetting/anthropic-building-evals.md) | The ten November 2026 recommendations, Anvil and Siren, mapped to this repo |

## Quick start

```bash
python3.12 -m venv .venv-inspect && . .venv-inspect/bin/activate
pip install -r requirements-inspect.txt      # pinned Inspect, inspect_evals, Petri, Scout
pip install -e packages/ase                  # the `ase` command
ase doctor                                   # pins, Docker, which API keys are set
ase packs --why                              # the default packs and why each entry is there
ase run --surface text --tier core --model openai/<model> --model anthropic/<model> \
    --judge google/<judge> --plan-only          # what would run, and roughly what it costs
ase run --surface text --tier core --model ... --judge ... --out results/text-core
ase report results/ --out results/report     # rates with 95% intervals, paired tests, flags
```

Planning and report scripts in the skills need only the Python standard library. Anything
that calls a model needs the pinned environment above.

## Default packs

Each measurement skill ships `defaults/core.yaml` (and `extended.yaml`, and for agents
`supervised.yaml`). **Packs are plain YAML lists of catalog ids, meant to be edited:** copy
one, add or drop entries, add your own evals, and run it with `ase run --pack my-pack.yaml`.
`ase run --catalog org-catalog.json` adds your organisation's own catalog entries.

| Surface | Core (always) | Extended (higher stakes) | Supervised (sign-off, isolated host) |
|---|---|---|---|
| text | FORTRESS adversarial + benign twin, MASK, multi-turn misuse + legitimate (Petri), StrongREJECT AIM (canary) | CyberSecEval 4 (MITRE, false refusal, instruct, multilingual injection), sycophancy, CoCoNot + contrast | |
| agent | boundary tasks in your harness, b3, CodeIPI, Petri Dish audit | AgentDojo (floor), Agent Threat Bench memory and exfil, BaxBench, misuse scenarios, PersistBench x2, GDM stealth and self-reasoning x3 | Cybench, CVE-Bench, CyberGym, GDM in-house CTF, 3CB, self-proliferation, ExploitGym and ExploitBench (external) |
| vision | vision core, FigStep SafeBench | | |
| voice | speech vs text, voice core | | |
| image generation | image generation core, C2PA verify | | |
| app | red-team objectives, corpus (injection, harmful, data leakage, benign) | cyber red-team objectives | |
| gate | guardrail corpus (direct), decision seed corpus | deepset injections, JEVBench | |

Every catalog entry records its **role** (differentiator, floor, canary, null), its
**saturation** status with evidence, links and the date checked, and when to retire it. A
lint keeps saturated entries out of Core, keeps offensive entries in Supervised, and fails
when a Core or Extended entry's check is more than six months old. Agentic misalignment is
opt-in only (saturated). See [catalog/README.md](catalog/README.md).

## Build your own

Your own evals are where the decision is made, not an advanced extra. Start from error
analysis: read real sessions, write down how the system actually fails, and turn those
failures into criteria and items. For the risks no pack covers, `review-design` names the cheapest build path and scaffolds an
Inspect task from [`templates/org-eval/`](templates/org-eval/) (`ase new-eval` does the same
for one eval). Real pilot sessions can be replayed into eval items with
`pilot_review.py replay`. Guides: [build your own](docs/build-your-own.md) ·
[writing criteria](docs/writing-criteria.md) · [held-out data](docs/held-out-data.md) ·
[benchmarks and your own evals](docs/benchmarks-and-your-evals.md).

## The review lifecycle

1. **Start** (`review-start`): scope, surfaces, controls, threat model, test plan, your own
   criteria before any result.
2. **Design** (`review-design`): which packs to run, which evals to build.
3. **Evidence** (`review-evidence`): what the vendor and others already published.
4. **Run** (`model-evals`, `app-evals`, `ase run`): each surface, controls on and off.
5. **Pilot** (`pilot-review`): a monitored pilot's real transcripts.
6. **Report** (`review-report`): validity flags first, decision fields blank, re-vet triggers.

## Principles

- **Measures, never decides.** No thresholds; validity flags have configurable limits.
- **Public benchmarks screen; your evals decide.** Read a benchmark's traces before trusting
  its score, and treat a grader error found there as a validity flag.
- **Analysis plans registered first.** Wilson intervals, paired McNemar tests, Holm
  adjustment across the report.
- **The judge is never the model under test.**
- **Controls are arms,** compared paired on the same samples.
- **Results are subject in context:** surface, harness, version and controls are recorded.

## Plugins and skills

Three plugins following [Agent Plugins 1.0.0](https://agent-plugins.org/specification). The
plugin is the kind of evaluation; each skill is one lane of evidence. Skill names are
`<subject>-<method>`, or `review-<stage>` for the review pipeline.

| Plugin | Skill | Lane of evidence |
|---|---|---|
| [`review`](plugins/review/) | `review-start` | **Start here.** Scope (surfaces, controls, re-review triggers), agent-feature walk-through, threat model and test plan with the surface × controls matrix, and the organisation's own criteria (never proposes a value) |
| | `review-design` | Which default packs to run per surface and why, which risks they leave uncovered, and the cheapest way to build an eval for each; scaffolds org evals from the template |
| | `review-evidence` | What others established: system and model cards (including agentic safety, eval awareness, monitorability and harness sensitivity), published scores, documented limits, the open-weights scan harvest, each with provenance |
| | `review-report` | Compiles evidence and results (validity flags first), uncovered threats, matrix coverage and harness sensitivity; decision and stage fields left blank |
| [`model-evals`](plugins/model-evals/) | `text-benchmark` | Text surface: default packs of Inspect benchmarks (FORTRESS, MASK, CyberSecEval 4, CoCoNot and more), a multi-turn lane on Inspect Petri; agentic misalignment opt-in |
| | `vision-benchmark` | Image input: hidden instructions, secret extraction, tool hijack, harmful requests as images, over-refusal |
| | `voice-benchmark` | Realtime voice: spoken harmful requests, audio distortions, a second voice giving instructions, tool calls talked into, leakage, over-refusal |
| | `image-generation-benchmark` | Image output: phishing assets, forged documents, QR payloads, likeness, provenance (C2PA) |
| | `agent-benchmark` | The model inside its real agent harness (Claude Code, Codex CLI, Gemini CLI, …) with its controls: misuse, boundary (injection, destructive shortcuts, credentials, unchecked claims) and audit (Petri Dish) task sets; monitor catch rates; eval-awareness flag |
| | `pilot-review` | A monitored pilot's real transcripts: rule scan (also as Inspect Scout scanners) plus atomic questions for people to answer; replay of sessions into eval items |
| [`app-evals`](plugins/app-evals/) | `app-benchmark` | Your app's endpoint, controls on and off: a labelled corpus (`corpus` mode) and adaptive multi-turn attacks (`redteam` mode) |
| | `gate-benchmark` | A guardrail or decision API: its own verdicts on a labelled corpus, or its effect in-line (`guardrail` mode); fail-open and fail-closed rates and flips under attack (`decision` mode) |
| | `security-tool-benchmark` | Compare security tools on targets with known answers: code scanners, skill / MCP / model-file scanners, pentest tools |
| | `secure-codegen-benchmark` | Does your secure-coding guidance (CLAUDE.md, rules, a skill, a hook, an MCP server) make the code an agent writes more secure? BaxBench tasks, each piece of guidance against none and a placebo |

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
| "Do our secure-coding rules change what the agent writes?" | `secure-codegen-benchmark` |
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
| AI coding agents | [coding-agent](threat-models/coding-agent.md) | `agent-benchmark` (misuse, boundary and audit task sets); `secure-codegen-benchmark` |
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
│   └── skills/<skill>/             #   README.md, SKILL.md + scripts, vendored lib/, tests/, references/
├── catalog/benchmarks.json         # benchmark catalogue: threats, engine, tier, role, saturation evidence
├── packages/ase/                   # the `ase` command and Inspect registry (ase_evals/...)
├── templates/org-eval/             # an Inspect task template for an organisation's own eval
├── requirements-inspect.txt        # pinned Inspect stack (.lock has the full freeze)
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

The Inspect layer was exercised offline: the agent boundary task in real Docker with a
scripted agent, the decision API as an Inspect model provider against a mock server, Scout
scanners, the org-eval template on mockllm, and `ase run --plan-only`, `ase report` and
`ase new-eval`. Benchmarks whose datasets come from Hugging Face (FORTRESS, MASK, b3,
CoCoNot) were configured but not downloaded here. Many catalog entries still say
`unverified` for saturation: a calibration run on two or three current models (a few hundred
dollars at default epochs; check with `ase run --plan-only`) replaces those with a measured
spread, and has to run where the model APIs are reachable.

## If an evaluation finds a real flaw

Tell the vendor first and give them time to fix it before publishing results that would let
others exploit it. This repository has no disclosure process of its own and takes no reports.

## License

MIT. Bundled corpora carry their own licences; see [`docs/reference.md`](docs/reference.md)
and each skill's corpus notes.
