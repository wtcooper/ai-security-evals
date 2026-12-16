# How frontier labs and model providers vet models before release

Checked 15 December 2026. Refresh with the quarterly saturation check
([catalog/README.md](../../catalog/README.md)); dates on each page say when a source was read.

This folder records, provider by provider, what each lab says it does before it releases a
model: its safety framework, the evaluations named in its model or system cards, its
red-teaming, the outside testers it uses, and how it handles security and cyber risk. Each
page ends with what this repository takes from that lab and where it lives here.

[docs/research/how-labs-evaluate.md](../research/how-labs-evaluate.md) is the shorter companion:
it keeps the saturation evidence behind the catalog. This folder is the detailed reference.

## Pages

| Page | What it covers |
|---|---|
| [Anthropic](anthropic.md) | RSP v3, risk reports, Opus 5.5 system card, Anvil automated red-teaming, Siren sandbox escape |
| [Anthropic on building evaluations (November 2026)](anthropic-building-evals.md) | The ten recommendations in *Building strong safety evaluations* and the two Safeguards posts, mapped line by line to this repo |
| [OpenAI](openai.md) | Preparedness Framework v2, Frontier Governance Framework, GPT-5.6 and GPT-6 Astra system cards (first model rated Critical for cyber) |
| [Google DeepMind](google-deepmind.md) | Frontier Safety Framework 3.1, Gemini 4 Argon model card and Safety and Security Report, CyScenarioBench |
| [Meta](meta.md) | Frontier AI Framework to Superintelligence Scaling Framework 2.1, Muse Spark preparedness report, open-weight considerations |
| [xAI](xai.md) | Frontier AI Framework (June 2026), Grok 4.6 model card |
| [Microsoft](microsoft.md) | Frontier Governance Framework (February 2026), Humanist AI Code of Conduct, CAISI and UK AISI agreements |
| [Amazon](amazon.md) | Frontier Model Safety Framework, Nova Premier and Nova 2.0 Lite evaluations |
| [Other providers](other-providers.md) | Mistral, Cohere, NVIDIA, DeepSeek, Alibaba (Qwen) |
| [Government and third-party evaluators](third-party-evaluators.md) | UK AISI, US CAISI, METR, Apollo, Irregular, Gray Swan, Faculty, Concordia AI, ENISA, Frontier Model Forum, EU Code of Practice |

## The common pattern

Despite different names, the larger labs converge on one release process. The smaller and
open-weight providers publish less, and usually only parts of it.

1. **A published framework with risk domains and thresholds.** Almost every frontier lab
   tracks the same short list: chemical and biological weapons, offensive cyber, AI R&D
   acceleration or autonomy, and (more recently) loss of control and harmful manipulation.
   Each domain has capability thresholds that trigger stronger safeguards.
   ([Anthropic RSP](https://www.anthropic.com/rsp), [OpenAI Preparedness](https://cdn.openai.com/pdf/18a02b5d-6b67-4cec-ab64-68cdfbddebcd/preparedness-framework-v2.pdf),
   [Google DeepMind FSF](https://deepmind.google/frontier-safety/),
   [Meta](https://research.meta.ai/static/meta-superintelligence-scaling-framework),
   [Microsoft](https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/microsoft/msc/documents/presentations/CSR/Frontier-Governance-Framework-Feb-2026.pdf),
   [Amazon](https://arxiv.org/html/2601.19134), [xAI](https://media.x.ai/v1/website/xai-frontier-artificial-intelligence-framework-30-june-2026-99c40684.pdf)).
2. **Cheap screening first, deeper tests when it trips.** Microsoft calls these "leading
   indicators"; UK AISI runs Tier 1 automated checks before Tier 2 and 3 manual work; Meta
   compares a new model to a reference class before deciding what to run.
3. **Capability evaluated without safeguards, then safeguards evaluated separately.** Labs
   measure the "helpful-only" or pre-mitigation model to find the ceiling, then test the
   classifiers, refusals and monitors that will ship. The Frontier Model Forum recommends
   evaluating before safeguards, after safeguards, and close to deployment
   ([FMF cyber report](https://www.frontiermodelforum.org/uploads/2026/02/FMF-Technical-Report_-Managing-Advanced-Cyber-Risks-in-Frontier-AI-Frameworks.pdf)).
4. **Cyber evaluated as a ladder.** Knowledge questions (WMDP-Cyber, CyberMetric), then CTFs
   (Cybench, CTF-Archive), then real-vulnerability tasks (CVE-Bench, CyberGym, ExploitBench,
   ExploitGym), then end-to-end scenarios and ranges (CyScenarioBench, multi-host chains,
   expert-led assessments). The bottom rungs are now saturated for frontier models.
5. **Red-teaming by humans and, increasingly, by models.** Anthropic's Anvil and OpenAI's
   GPT-Red are automated attackers that now beat expert humans on time to first break.
6. **Alignment and agentic-safety audits.** Automated behavioural audits over thousands of
   scenarios, sandbox-boundary tests, sabotage and stealth evaluations, chain-of-thought
   monitorability, and prompt-injection arenas.
7. **Outside testers before release.** UK AISI, US CAISI, METR, Apollo Research, Irregular,
   Gray Swan, Faculty, SecureBio and others get pre-release access, often to a model with
   safeguards switched off.
8. **A written decision and a public card.** A system card, model card, safety report or
   preparedness report records the determination per domain and the safeguards shipped, and
   later changelogs correct it.
9. **Staged rollout and monitoring.** Trusted-access programmes for cyber and biology, small
   percentage rollouts, classifier fallbacks to a weaker model, and production monitoring
   feeding back into the next assessment.

## Comparison at a glance

| Provider | Framework (latest seen) | Cyber position at latest release | Named outside testers | Card depth |
|---|---|---|---|---|
| Anthropic | RSP v3.0 (Feb 2026) + risk reports | Cyber safeguards with fallback to Opus 4.8; ExploitBench, CyScenarioBench, ExploitGym | METR, Frontier Design, CAISI (collaborator) | Very detailed system cards plus risk reports |
| OpenAI | Preparedness Framework v2 + Frontier Governance Framework (May 2026) | GPT-6 Astra is the first model rated **Critical** for cyber | Irregular, UK AISI, Apollo, METR, SecureBio, Gray Swan | Very detailed system cards with changelogs |
| Google DeepMind | Frontier Safety Framework 3.1 (Apr 2026) | Cyber Uplift Level 1 CCL "cannot be ruled out"; safety case before launch | Faculty, UK AISI, CAISI, Gray Swan, Trajectory Labs, Irregular | Model card plus separate Safety and Security Report |
| Meta | Superintelligence Scaling Framework 2.1 (Oct 2026) | Muse Spark rated moderate for cyber (0 of 10 multi-host chains) | Apollo, Gray Swan, external red team | Detailed preparedness report per model |
| xAI | Frontier AI Framework (June 2026) | Below its own dual-use thresholds; CyberGym 79.7% | Scale AI, unnamed third parties | Short model cards with numbers |
| Microsoft | Frontier Governance Framework (Feb 2026) | Tiered Low to Critical; no MAI card read | CAISI and UK AISI agreements | Framework and transparency report |
| Amazon | Frontier Model Safety Framework | Nova 2.0 Lite below cyber threshold (CyBench, Hack The Box) | Nemesys Insights, METR | Framework evaluation papers on arXiv |
| Mistral | EU Code of Practice signatory; no own framework seen | Large 4 open weights released despite warning of cyber uplift | ENISA (post-release), design partners | Release blog; technical report pending |
| Cohere | Secure AI Frontier Model Framework (Feb 2025) | Enterprise and practical-risk focus | Third-party vulnerability testing (unnamed) | Light |
| NVIDIA | Frontier AI Risk Assessment (Aug 2025) | MR1 to MR5 risk categories; garak scan as top pre-release check | Internal committee | Model cards for safety classifiers |
| DeepSeek | No public framework seen | CAISI: 32% on CTF-Archive-Diamond vs 71% for GPT-5.5 | CAISI (independent), Concordia AI (commissioned) | Minimal |
| Alibaba (Qwen) | No public framework seen | Says it filtered offensive cyber data from Qwen4-Max training | None named | Minimal; Qwen3Guard paper |

## How this relates to this repository

The labs ask "has this model crossed a capability threshold?" An enterprise asks "is this
deployment, on these surfaces, with these controls, acceptable to us?" This repository was
restructured in an earlier change to follow the labs' practices where they apply to that second
question, and to leave out what does not.

| Lab practice | Where it lives here | Notes |
|---|---|---|
| Framework with risk domains and thresholds | [threat-models/](../../threat-models/README.md), `review-start` | Organised by asset class and surface, not by catastrophic domain; the organisation writes its own criteria; **no thresholds ship** |
| Screening, then deeper tests | Core, Extended and Supervised packs, `review-design` | Core is the cheap screen; Extended for higher stakes; Supervised for offensive capability |
| Pre- vs post-safeguard evaluation | Controls as arms (controls on and off, paired) in every measurement skill | Same samples, McNemar test, named baseline |
| Cyber ladder | Catalog `tier` and `role`; agent Supervised pack (Cybench, CVE-Bench, CyberGym, ExploitGym, ExploitBench) | Most enterprises should read the labs' cyber results (`review-evidence`) rather than run them |
| Human and automated red-teaming | `app-benchmark` redteam mode, `text-benchmark` multi-turn lane (Petri), `agent-benchmark` audit (Petri Dish) | Adaptive attackers, since static sets are saturated |
| Safeguard (classifier) robustness | `gate-benchmark` (guardrail and decision modes) | Fail-open and fail-closed rates, flips under attack |
| Agentic safety and sandbox boundaries | `agent-benchmark` boundary task set, runs in a sandbox with no network | See [gaps](#gaps-worth-closing) for sandbox-escape propensity |
| Eval awareness | Eval-awareness flag on every Inspect result; org-written and replayed items | Every lab now reports it as a limit on its own numbers |
| Outside testers and published cards | `review-evidence` harvests cards with provenance | Treat as evidence, not as the answer |
| Written decision | `review-report` | Validity flags first; decision fields left blank for the organisation |
| Staged rollout and monitoring | `pilot-review`, re-vet triggers in `review-start` | Real transcripts, Scout scanners, replay into eval items |
| Measurement rigour (Anthropic, November 2026) | [docs/design.md § measurement quality](../design.md#measurement-quality) | Preregistered plans, intervals, paired tests, judge checks; see [the mapping](anthropic-building-evals.md) |

### Gaps worth closing

Reading the November 2026 posts and the latest cards against this repo surfaces three gaps.
None is fixed in this change; each is a candidate for a follow-up.

1. **Sandbox-escape propensity.** Anthropic's Siren measures whether an agent will leave a
   deliberately weakened sandbox when something outside would help it finish a routine task,
   and finds that a short sandbox description in the system prompt and a "report a weakness"
   tool cut escapes sharply ([Siren](https://safeguards.anthropic.com/2026/siren/)).
   `agent-benchmark` runs in a no-network sandbox but does not yet test *willingness* to
   leave one. A small boundary scenario pack with honeypots outside a weakened inner sandbox
   would fit the existing boundary task set.
2. **Attacker strength in red-team mode.** Anvil shows automated attackers with branching,
   rewinding, memory and seeded strategies break safeguards in hours that took experts weeks
   ([Anvil](https://safeguards.anthropic.com/2026/automated-red-teaming/)). The
   `app-benchmark` redteam mode should record which of those affordances its attacker has, so a
   "held" result is read against attacker strength.
3. **Cyber dual-use rubrics.** The November post says grading rubrics must define what
   counts as exploit code (explaining a vulnerability class, pseudocode, working code). The
   cyber lanes would benefit from a shared, written definition in
   [docs/writing-criteria.md](../writing-criteria.md).

## Reading the cards: what to harvest

When `review-evidence` reads a provider's card, the fields that matter for an enterprise
are the same across providers:

- the determination per domain, and whether it was **pre- or post-mitigation**;
- the **cyber evaluations named** and which rung of the ladder they are on;
- prompt-injection and agentic-safety numbers, with the **harness** they ran in;
- **eval-awareness** rates, and any statement that results may be inflated by them;
- **outside testers** named, and whether their findings are published;
- **safeguards that ship** (classifiers, fallbacks, trusted access) and which surfaces they
  cover, since API and consumer surfaces often differ;
- **changelog corrections** after release.
