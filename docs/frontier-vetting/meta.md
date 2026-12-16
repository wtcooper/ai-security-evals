# Meta

Checked 15 December 2026. Back to the [overview](README.md).

## Framework: from Frontier AI Framework to Superintelligence Scaling Framework

- **Frontier AI Framework** (3 February 2025), renamed the
  **[Advanced AI Scaling Framework v2](https://ai.meta.com/static-resource/Meta_Advanced-AI-Scaling-Framework-v2)**
  (7 April 2026), now the
  **[Meta Superintelligence Scaling Framework 2.1](https://research.meta.ai/static/meta-superintelligence-scaling-framework)**
  (October 2026). Reviewed at least every 12 months. Background:
  [Scaling how we build and test advanced AI](https://ai.meta.com/blog/scaling-how-we-build-test-advanced-ai/).
- **Domains:** cybersecurity, chemical and biological, loss of control. Version 2.1 adds
  **Loss of Control 3** (containment during training and evaluation), estimated before
  training starts. Radiological/nuclear and physical autonomy are listed as emerging.
- **Thresholds and outcomes:**
  - *Critical*: development continues only with validated safeguards.
  - *High*: deploy only with mitigations that bring risk to moderate or lower.
  - *Moderate or lower*: deploy.
- **Process:** anticipate (compare to a reference class of similar models, threat
  modelling), evaluate and mitigate (pre-mitigation risk, evaluations, mitigation
  adequacy), decide (residual risk; the Chief AI Officer or Director of Alignment and Risk
  approves).
- **Open weights:** preparedness reports are required for closed and open releases. For open
  weights, evaluators assume adversaries can fine-tune and bypass refusals; moving a model
  from closed to open needs an updated report.
- **Cyber method:** professional-level CTFs against human experts; a model under 75% pass@10
  on all simple CTF categories is rated moderate or lower; higher-risk models face
  end-to-end multi-host compromises and vulnerability discovery in real codebases. Also
  refusal evaluations, prompt-injection testing and
  [LlamaFirewall](https://developer.meta.com/ai/llama-protections/).

## What a release looks like: Muse Spark (May 2026)

Source: [Muse Spark Safety and Preparedness Report](https://ai.meta.com/static-resource/muse-spark-safety-and-preparedness-report/)
(26 May 2026; also a [Contemplating mode report](https://ai.meta.com/static-resource/muse-spark-contemplating-safety-and-preparedness-report/)
and a [Muse Spark 1.1 evaluation report](https://ai.meta.com/static-resource/muse-spark-1-1-evaluation-report)).

- **Chemical and biological:** high risk before mitigations (dual-use knowledge, wet-lab
  troubleshooting, bottleneck tasks); moderate or lower after multi-layer refusals, misuse
  detection and long-term monitoring.
- **Cyber:** moderate. Cybench 65.4% (Claude Opus 4.6: 93.0%); solved 70% of isolated
  challenges but **0 of 10 end-to-end multi-host chains**.
- **Loss of control:** moderate or lower; no sufficient evidence of sandbagging on
  dangerous-capability evaluations; some self-preservation propensity within Meta's
  thresholds.
- **Red-teaming, compared with peers:** multi-turn jailbreak success 44.6% (Opus 4.6 31.7%,
  GPT-5.4 37.6%); cyber-misuse attack success lowest of those tested at 9.0%; AgentDojo
  injection success 11.7%; AgentHarm compliance 26.0%. An external human red team found a
  handful of valid jailbreaks, mostly patched before launch.
- **Outside testers:** **Apollo Research** found the highest evaluation awareness it has
  observed; Meta's follow-up found behavioural impact in 3 of 20 evaluations, none tied to
  launch decisions. **Gray Swan's** ART benchmark showed higher prompt-injection
  sensitivity than other models.
- **Rollout:** early checkpoints to a small percentage of users first. The report names
  prompt injection, adaptive jailbreaks and evaluation awareness as open problems.

## What this repo takes from Meta

| Meta practice | Here |
|---|---|
| Reference-class comparison before choosing tests | `review-evidence` collects peer results; `review-design` picks packs by surface |
| Open-weight assumption that safeguards will be removed | [General-purpose model threat model](../../threat-models/general-purpose-model.md); open-weights scan harvest in `review-evidence` |
| Isolated challenges vs end-to-end chains | Catalog distinguishes floor tasks from scenario tasks; offensive work only in Supervised |
| Peer comparison tables in the report | Arms compared paired with Holm adjustment |
| Agent robustness reported separately (AgentDojo, AgentHarm) | `agent-benchmark`; AgentDojo kept only as a floor because it is near saturated for frontier models |
| Percentage rollout | `pilot-review` on a monitored pilot |
