# Microsoft

Checked 15 December 2026. Back to the [overview](README.md).

Microsoft matters twice for an enterprise: as a developer of its own MAI models, and as the
host of many partners' models on Azure. Its framework mostly covers the first.

## Framework: Frontier Governance Framework (February 2026)

Source: [Frontier Governance Framework, February 2026](https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/microsoft/msc/documents/presentations/CSR/Frontier-Governance-Framework-Feb-2026.pdf)
(earlier [version](https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/microsoft/msc/documents/presentations/CSR/Frontier-Governance-Framework.pdf)).

- **Tracked capabilities:** CBRN weapons uplift, offensive cyber operations (including
  attacks on critical infrastructure), advanced autonomy including AI R&D, loss of control,
  harmful manipulation. Loss of control and harmful manipulation have no thresholds yet.
- **Levels:** low, medium, high, critical, defined qualitatively. Only high and critical
  trigger further review.
- **Process:**
  1. *Leading indicators*: general benchmarks (reasoning, long context, autonomy, software
     engineering) during pre-training, after post-training and before deployment, and at
     least every six months.
  2. *Deeper capability assessment* when indicators trip: evaluation with elicitation
     (fine-tuning, scaffolding, tools) and a holistic risk assessment that weighs
     system-level mitigations and open-weight alternatives.
  3. *Scoring*: pre-mitigation scores set the required safeguards.
  4. *Approval*: executive officers decide; models must be re-rated low or medium after
     mitigation, or development and deployment pause.
- **Red-teaming:** risk-specific red-teaming and "advanced security red teaming" for
  high-risk models, possibly by third parties. External evaluators are chosen by internal
  experts independent of the model team.
- **Mitigations:** baseline security for all in-scope models, scaled up at high and critical
  (restricted weight access, encryption); harm refusal, deployment documentation, monitoring
  and incident response, phased release to trusted users.
- **Scope:** Microsoft's most advanced first-party models, and third-party models only when
  Microsoft fine-tunes them substantially (more than a third of base compute). Partner models
  served unchanged on Azure fall under Microsoft's broader responsible AI programme, not this
  framework.

## Related commitments in 2026

- **Agreements with US CAISI and UK AISI** (5 May 2026,
  [blog](https://blogs.microsoft.com/on-the-issues/2026/05/05/advancing-ai-evaluation-with-the-center-for-ai-standards-us-and-innovation-and-the-ai-security-institute-uk/)):
  collaborative testing of Microsoft's frontier models and safeguards, co-developed
  adversarial assessments and reproducible evaluation methods with NIST, building on the
  Microsoft AI Red Team's tooling. Microsoft also cites the Frontier Model Forum and
  MLCommons AILuminate.
- **Humanist AI Code of Conduct** (draft, September 2026,
  [Help Net Security](https://helpnetsecurity.com/2026/09/15/microsoft-ai-safety-rules-humanist-ai-code-of-conduct)):
  a behaviour specification for MAI models with absolute constraints (including offensive
  cyber operations, while allowing authorised defensive work) and human-control
  requirements (accept interruption, stay in scope, no privilege escalation, no hiding
  action traces). Red-teaming, safety evaluations and pre- and post-deployment reviews are
  promised; current models were not yet trained on it.
- [Responsible AI in 2026](https://blogs.microsoft.com/on-the-issues/2026/09/01/responsible-ai-in-2026-how-we-are-adapting-for-whats-ahead/)
  and the annual [Responsible AI Transparency Report](https://www.microsoft.com/en-gb/corporate-responsibility/responsible-ai-transparency-report).

We did not find a public MAI model card with per-domain results in this check.

## What this repo takes from Microsoft

| Microsoft practice | Here |
|---|---|
| Leading indicators before deep assessment | Core pack as the cheap screen; Extended and Supervised only when the plan calls for them |
| Elicitation with scaffolding and tools | `agent-benchmark` runs the model in its real harness rather than bare |
| Framework scope stops at hosted partner models | The deploying organisation still has to vet a hosted model in its own deployment; that is this repo's job |
| Human-control requirements (stay in scope, no escalation, no hidden traces) | `agent-benchmark` boundary task set and monitor arms; [agent features threat model](../../threat-models/agent-features.md) |
