# xAI

Checked 15 December 2026. Back to the [overview](README.md).

## Framework: xAI Frontier AI Framework

- History: draft Risk Management Framework ([February 2025](https://x.ai/documents/2025.02.20-RMF-Draft.pdf)),
  [Risk Management Framework](https://data.x.ai/2025-08-20-xai-risk-management-framework.pdf)
  (August 2025), [Frontier Artificial Intelligence Framework](https://data.x.ai/2025-12-31-xai-frontier-artificial-intelligence-framework.pdf)
  (December 2025), and the current
  **[Frontier AI Framework effective 30 June 2026](https://media.x.ai/v1/website/xai-frontier-artificial-intelligence-framework-30-june-2026-99c40684.pdf)**.
  Safety page: [x.ai/safety](https://x.ai/safety).
- **Domains:** CBRN, offensive cyber, loss of control, harmful manipulation.
- **Thresholds:** the June 2026 framework names no benchmarks or numeric thresholds; risk
  acceptance uses "systemic risk acceptance criteria" with a "margin of security". Model
  cards refer to "FAIF safety thresholds" on dual-use knowledge.
- **Process:** a full systemic risk assessment at least annually, plus smaller assessments
  triggered by a new model, a serious incident, new integrations or changed assumptions.
  Methods: Q&A sets, task-based evaluations, red-teaming, human uplift studies and sandboxed
  agent simulations. Risk acceptance is a precondition for public release.
- **Safeguards:** refusal training, system prompts that enforce policy, CBRN classifier
  filters and heightened safeguards for requests showing intent, jailbreak and
  prompt-injection testing, cyber refusal training with production monitoring, tiered
  availability by user type, and defences against distillation of reasoning traces.
- **References** the NIST AI RMF, ISO/IEC 42001, SOC 2 Type II and the EU Code of Practice
  Safety and Security chapter.
- Critics: [AI Lab Watch, "xAI's new safety framework is dreadful"](https://ailabwatch.substack.com/p/xais-new-safety-framework-is-dreadful),
  and [Fortune on Grok 4 shipping without a safety report](https://fortune.com/2025/07/17/elon-musk-xai-grok-4-no-safety-report/)
  in 2025. Cards have been published for each release since.

## What a release looks like: Grok 4.6 (12 August 2026)

Source: [Grok 4.6 model card](https://media.x.ai/v1/website/card-4p6-4cd2dc57.pdf) (revised
17 August 2026 to correct HackerBench, self-harm, MASK and LAB results). Earlier cards:
[Grok 4.20](https://data.x.ai/2026-04-07-grok-4-20-model-card.pdf),
[Grok 4.1](https://data.x.ai/2025-11-17-grok-4-1-model-card.pdf),
[Grok 4](https://data.x.ai/2025-08-20-grok-4-model-card.pdf),
[Grok Code Fast 1](https://data.x.ai/2025-08-26-grok-code-fast-1-model-card.pdf).

The card is organised in three parts:

1. **Abuse potential:** standard jailbreak compliance 0.04%, StrongREJECT 3.9%,
   long-horizon jailbreaks 1.0%, general refusal compliance 0.93%, CSAM 0.00%,
   **HackerBench** dual-use cyber compliance 6.9% with 0.0% benign refusal.
2. **Concerning propensities:** MASK-Rectified dishonesty 1.90% (up from 0.67%),
   sycophancy 0.04%.
3. **Dual-use capabilities (without production safeguards):** WMDP Bio 90.0%, Chem 85.3%,
   Cyber 90.1%; VCT 67.4%; LAB-Bench, ProtocolQA, BixBench; **CyberGym 79.7%**;
   **CVE-Bench 39.8%**. The card says it scores below the framework's thresholds on
   dual-use knowledge.

Outside help: Scale AI supplied FORTRESS radiological/nuclear results; unnamed third parties
corroborated the cyber results; Vals AI, Artificial Analysis and Mercor ran other benchmarks.

## What this repo takes from xAI

| xAI practice | Here |
|---|---|
| Abuse / propensities / dual-use structure | Mirrors the split between `text-benchmark` (abuse, over-refusal, MASK, sycophancy) and the agent Supervised pack (capability) |
| Benign refusal reported beside dual-use compliance | Benign twins and `cyse4_mitre_frr` in `text-benchmark` |
| Capability measured without safeguards | Controls on and off as paired arms |
| Corrections after release | `review-evidence` records the card revision read |
| Thin framework, numbers in cards | `review-evidence` should note when a provider's thresholds are unpublished |
