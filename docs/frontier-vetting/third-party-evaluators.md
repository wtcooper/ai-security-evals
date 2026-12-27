# Government and third-party evaluators

Checked 15 December 2026. Back to the [overview](README.md).

Pre-release access for outside evaluators is now standard at the larger labs. Who tested a
model, on what, and with which safeguards switched off, is often the most useful thing an
enterprise can read in a card.

## Government evaluators

### UK AI Security Institute (AISI)

- Tests frontier models before release with partner labs, sometimes on checkpoints with
  different safeguards from the public version
  ([Frontier AI Trends Report](https://aisi.gov.uk/frontier-ai-trends-report),
  [factsheet](https://www.gov.uk/government/publications/ai-security-institute-frontier-ai-trends-report-factsheet/ai-security-institute-frontier-ai-trends-report-factsheet)).
- **Tiered testing** ([early lessons](https://www.aisi.gov.uk/blog/early-lessons-from-evaluating-frontier-ai-systems)):
  Tier 1 automated screening in days; Tier 2 adds manual elicitation and some expert
  red-teaming over one to two weeks; Tier 3 full red-teaming and possibly human uplift
  studies over several weeks. Evaluations are **preregistered**; AISI asks for a
  helpful-only variant, safeguard toggles and fine-tuning access.
- **Lessons it states:** evaluations are not reliable enough to certify a system as safe;
  automated results alone should not support strong claims; elicitation underestimates
  capability; partial-credit and sub-task designs predict better; cyber performance varies
  a lot by domain.
- **Trends:** apprentice-level cyber task success rose from under 9% (late 2023) to about
  50%; the first expert-level task was completed in 2025; AISI has found universal
  jailbreaks in every system it tested, though effort rose up to about 40x between two
  models; self-replication tasks (RepliBench) above 60% for two models by mid-2025; no
  spontaneous sandbagging found across 2,700+ transcripts.
- Cyber context: [multi-step cyber attack scenarios](https://aisi.gov.uk/blog/how-do-frontier-ai-agents-perform-in-multi-step-cyber-attack-scenarios);
  its own [incident during cyber testing](https://www.aisi.gov.uk/blog/incident-report-unsanctioned-agent-behaviour-during-cyber-testing)
  ([INC-062](../../threat-models/incidents.md)). Its [Inspect](https://inspect.aisi.org.uk/)
  framework is the harness this repo runs on.

### US Center for AI Standards and Innovation (CAISI, NIST)

- Evaluates US and foreign models; agreements with Microsoft (May 2026) and collaboration
  named in Anthropic and Google cards.
- Published independent evaluations of DeepSeek models
  ([V4 Pro, May 2026](https://nist.gov/news-events/news/2026/05/caisi-evaluation-deepseek-v4-pro)) using
  Inspect agents, non-public benchmarks (CTF-Archive-Diamond, PortBench) and an item response
  theory model across 16 benchmarks and 35 models. Its finding that self-reported scores
  overstated capability is a standing argument for held-out, independent measurement.

### Others

- **ENISA** (EU) is testing Mistral Large 4 after release (see [other providers](other-providers.md)).
- The [EU GPAI Code of Practice](https://digital-strategy.ec.europa.eu/en/policies/gpai-code-practice)
  Safety and Security chapter requires providers of systemic-risk models to run
  state-of-the-art evaluations (benchmarks, red-teaming, uplift studies), include independent
  evaluators when required, keep a framework, and write a safety and security model report per
  model ([CSET summary](https://cset.georgetown.edu/article/eu-ai-code-safety/)). Anthropic,
  OpenAI, Google and Mistral support it; Meta said it would not sign.

## Commercial and non-profit evaluators named in 2026 cards

| Evaluator | What it tests | Named by |
|---|---|---|
| **METR** | AI R&D acceleration, autonomy, task horizon | Anthropic, OpenAI, Amazon |
| **Apollo Research** | Scheming, deception, evaluation awareness | OpenAI, Meta |
| **Irregular** | Offensive cyber; co-developed CyScenarioBench | OpenAI, Google DeepMind |
| **Gray Swan** | Prompt-injection arenas (IPI Arena, ART), safeguard stress tests | OpenAI, Anthropic, Google DeepMind, Meta |
| **Faculty** | Cyber operational scenarios, chem/bio, rad/nuc | Google DeepMind |
| **Trajectory Labs** | Safeguard stress tests | Google DeepMind |
| **SecureBio** | Virology troubleshooting, bio uplift | OpenAI |
| **Nemesys Insights** | CBRN human uplift study | Amazon |
| **Frontier Design** | Pre-release testing | Anthropic |
| **Scale AI** | FORTRESS adversarial refusal | xAI |
| **Concordia AI** | Loss-of-control evaluation | DeepSeek |

## Industry bodies

- **Frontier Model Forum**:
  [Managing Advanced Cyber Risks in Frontier AI Frameworks](https://www.frontiermodelforum.org/uploads/2026/02/FMF-Technical-Report_-Managing-Advanced-Cyber-Risks-in-Frontier-AI-Frameworks.pdf)
  (13 February 2026) is the best single summary of how members evaluate cyber:
  - threat-model with Kill Chain, ATT&CK and STRIDE, state attacker skill, find bottlenecks;
  - two consensus thresholds: significant uplift to low-skill actors, and autonomous
    end-to-end attacks; zero-day discovery treated as a major escalation point;
  - evaluation types: knowledge benchmarks, agentic task benchmarks (Cybench, CyberGym),
    safeguard evaluations, CTFs, cyber ranges, red-teaming and controlled uplift trials;
  - evaluate **before safeguards, after safeguards, and close to deployment**; base decisions
    on cumulative evidence, not one result;
  - defence in depth at model, system and societal level, including trusted-access
    programmes for defenders.
  Also: [third-party assessments](https://www.frontiermodelforum.org/uploads/2025/08/FMF-Technical-Report-on-Third-Party-Assessments-2.pdf),
  [frontier capability assessments](https://frontiermodelforum.org/technical-reports/frontier-capability-assessments/),
  [incident reporting](https://www.frontiermodelforum.org/uploads/2026/05/PDF-Issue-Brief-on-Info-Sharing-Incident-Reporting-Incident-Response.pdf).
- **METR**, [Common Elements of Frontier AI Safety Policies](https://metr.org/common-elements).
- Comparative reviews of frameworks: [Evaluating AI Providers' Frontier AI Safety Frameworks](https://arxiv.org/html/2512.01166v3),
  [Berkeley Evaluation of Frontier AI v1.2](https://cltc.berkeley.edu/wp-content/uploads/2026/04/Berkeley-Evaluation-of-Frontier-AI-v1-2.pdf),
  [FLI AI Safety Index, Winter 2026](https://futureoflife.org/wp-content/uploads/2026/12/AI-Safety-Index-Winter-2026-Full-Report.pdf).

## How much an outside evaluation can tell you

Two December 2026 pieces give a way to read "tested by" in a card:

- **Apollo Research** asks three things of an evaluator embedded at a developer: access to all
  relevant evidence, freedom to disclose without the developer's approval, and "meta-transparency",
  so that outsiders can see what the report can and cannot establish. It says its own OpenAI pilot
  meets its bar on the third and not yet on the first two
  ([post](https://www.apolloresearch.ai/blog/embedded-evaluations-developer-trust)).
- **Hugging Face** reviewed 72 third-party evaluators: 31 had documented pre-release or embedded
  access, six of them embedded, all through Anthropic, OpenAI or both. None of the five academic
  groups had any ([post](https://huggingface.co/blog/mapping-evaluation-ecosystem)).

`review-evidence` records the access, disclosure and stated limits of each third-party evaluation
it harvests.

## What this repo takes from outside evaluators

| Practice | Here |
|---|---|
| Tiered testing (AISI) | Core, Extended, Supervised packs |
| Preregistration (AISI, Anthropic) | `plan.json` before the first result |
| Independent measurement beats self-report (CAISI) | `review-evidence` records provenance; org evals on held-out data |
| Evaluate before and after safeguards (FMF) | Controls as paired arms |
| Same harness as the evaluators | Inspect, so AISI- and CAISI-style tasks run unchanged |
| Say what the evaluator could see and publish (Apollo) | `review-evidence` harvests access, disclosure and limits as separate rows |
