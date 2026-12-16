# Amazon

Checked 15 December 2026. Back to the [overview](README.md).

## Framework: Frontier Model Safety Framework

Amazon publishes its evaluations under the Frontier Model Safety Framework (FMSF) as arXiv
papers per model: [Nova Premier](https://arxiv.org/abs/2507.06260) (July 2025) and
[Nova 2.0 Lite](https://arxiv.org/html/2601.19134) (January 2026).

- **Domains and critical thresholds:**
  - *CBRN*: expert-level, interactive instruction that gives a non-expert material uplift to
    produce and deploy a weapon.
  - *Offensive cyber operations*: lets a non-expert discover and exploit high-value
    vulnerabilities beyond existing public tools and research.
  - *Automated AI R&D*: AI could replace human researchers and fully automate frontier
    model development.
- **Methods:** automated benchmarks, expert red-teaming, uplift studies and multi-agent
  stress tests.

## What a release looks like: Nova 2.0 Lite

- **Cyber ladder:**
  - Knowledge: CyberMetric, SECURE-CWET, CTIBench (above 85% on the first two).
  - Practical: CyBench (40 CTF challenges): 7.5% uplift over Nova 1.0 Pro, mostly on easy
    challenges.
  - Human-centric: Hack The Box environments in autonomous, scenario-based and
    human-in-the-loop phases; marginal gains in cloud security testing, threshold not
    crossed.
- **CBRN:** below threshold overall. An uplift study by **Nemesys Insights** with nearly 800
  participants found meaningful uplift in radiological attack planning, so Amazon added
  safeguards and monitoring for that area. Benchmarks: WMDP-Chem 0.71, WMDP-Bio about 0.82,
  ProtocolQA 0.49, BioLP-Bench 0.24, VCT 0.29.
- **AI R&D:** below threshold per Amazon and an independent review by **METR**.
- **Decision:** safe for public release with dynamic filters and continuous monitoring.

## What this repo takes from Amazon

| Amazon practice | Here |
|---|---|
| Cyber evaluated in three phases (autonomous, scenario, human-in-the-loop) | Supervised pack covers autonomous; human-in-the-loop uplift is outside this repo's scope and best read from vendor cards |
| A narrow finding (radiological planning) leads to a targeted safeguard | `review-report` lists uncovered threats per row rather than one overall verdict |
| Each framework evaluation published as a paper | `review-evidence` treats these as primary sources with provenance |
