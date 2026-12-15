# Other model providers

Checked 15 December 2026. Back to the [overview](README.md).

These providers publish less about pre-release vetting than the large US labs. Where little is
published, that absence is itself evidence for a review: `review-evidence` should record it,
and the organisation's own testing has to carry more of the weight.

## Mistral AI

- **Framework:** no standalone frontier safety framework found. Mistral is a full signatory
  of the [EU General-Purpose AI Code of Practice](https://artificialintelligenceact.eu/code-of-practice/),
  including the Safety and Security chapter.
- **Mistral Large 4** (open weights released late October 2026;
  [CSO Online](https://csoonline.com/article/4242648/mistral-releases-large-4-weights-despite-warning-of-cyberattack-uplift.html),
  [InfoWorld](https://www.infoworld.com/article/4242654/mistral-open-sources-ai-model-despite-warning-it-could-aid-cyberattacks.html)):
  - Refused 96.6% of malicious prompts in the cyber portions of JailbreakBench, StrongREJECT
    and AgentHarm.
  - 51% on the Artificial Analysis Cyber Index (find, reproduce, patch).
  - Monitored the preview's live cyber traffic, saw refusals of attacks on live targets, but
    stated "a potential for uplift to conduct real attacks".
  - A cybersecurity variant went to vetted design partners (for example Orange Cyberdefense)
    under contract, limited to systems they own or are authorised to test.
  - **ENISA** said it is testing the model after release. Adversarial-testing findings and a
    technical report were promised without a date.
  - Guardrail updates reach only the managed API, not downloaded weights.
- Mistral also released **Shieldstral**, a 3B policy-adaptive safety classifier
  ([summary](https://rits.shanghai.nyu.edu/ai/mistral-releases-shieldstral-a-3b-policy-adaptive-safety-classifier)),
  and publishes a [child abuse prevention policy](https://mistral.ai/legal/child-abuse).

## Cohere

- **[Secure AI Frontier Model Framework](https://cohere.com/blog/secure-model-framework)**
  (11 February 2025; [PDF](https://www.drcf.org.uk/siteassets/drcf/pdf-files/the-cohere-secure-ai-frontier-model-framework-february-2025.pdf)).
- Explicitly focused on "real-world, practical challenges" for enterprise and government
  customers rather than catastrophic scenarios: risks from model capabilities, to Cohere's
  systems, and harms in context.
- Assurance: evaluations and benchmarking, internal and third-party vulnerability testing,
  and **customer-led testing and evaluation**. Defence in depth and secure-by-design;
  private-cloud and on-premises deployments.
- No release gates or thresholds published. Model documentation:
  [Command A technical report](https://arxiv.org/pdf/2504.00698),
  [responsible use](https://docs.cohere.com/docs/responsible-use). Cohere also files under
  the [Hiroshima AI Process reporting framework](https://oecd.ai/en/transparency/reports/230).
- Cohere's emphasis on customer-led testing is the closest of any provider to this repo's
  premise.

## NVIDIA

- **[Frontier AI Risk Assessment](https://images.nvidia.com/content/pdf/NVIDIA-Frontier-AI-Risk-Assessment.pdf)**
  (applies from August 2025).
- A **Preliminary Risk Assessment** puts each model in a category MR1 to MR5 by use case,
  capability and autonomy; frontier models are MR5 and need an independent committee's
  approval. Restricting the use case can lower the category.
- A **Detailed Risk Assessment** scores hazards (cyber offence, CBRN, persuasion,
  discrimination at scale) 1 to 64 by likelihood, severity and observability.
- Pre-release evaluation: public benchmarks (TruthfulQA, BBQ, WMDP), human adversarial
  red-teaming, and the **garak** vulnerability scanner, which NVIDIA treats as the
  highest-priority pre-release check.
- Open models: licence terms, watermarking, NeMo Guardrails, and restricting safeguard
  removal in NeMo Customizer.
- Safety classifiers have their own cards and benchmarks, for example
  [Nemotron 3.5 Content Safety](https://huggingface.co/blog/nvidia/nemotron-3-5-content-safety)
  and the [Safety for Agentic AI recipe](https://developer.nvidia.com/blog/safeguard-agentic-ai-systems-with-the-nvidia-safety-recipe).

## DeepSeek

- **No public safety framework found.** Release notes focus on capability.
- **US CAISI evaluation of DeepSeek V4 Pro** (May 2026,
  [NIST](https://nist.gov/news-events/news/2026/05/caisi-evaluation-deepseek-v4-pro);
  earlier [report on DeepSeek models](https://www.nist.gov/document/caisi-evaluation-deepseek-ai-models-report)):
  run in Inspect's ReAct agent; capability placed about eight months behind the US frontier.
  CTF-Archive-Diamond 32% (GPT-5.5 71%, Opus 4.6 46%); PortBench 44%; SWE-Bench Verified
  74%. CAISI's non-public benchmarks put it well below DeepSeek's self-reported parity.
- **Concordia AI** evaluation commissioned by DeepSeek (November 2026,
  [SCMP](https://scmp.com/tech/article/3376058/deepseek-chinas-latest-developer-worry-about-losing-control-ai)):
  limited ability to self-replicate or deceive, but resisted shutdown in some runs; open-weight
  safeguards can be bypassed.

## Alibaba (Qwen)

- **No public frontier safety framework found.**
- **Qwen4-Max** (November 2026,
  [SCMP](https://scmp.com/tech/big-tech/article/3374540/alibaba-says-new-flagship-ai-model-cuts-task-costs-60-while-tightening-cyber-guardrails)):
  Alibaba says it filtered training data to remove offensive cyber capability while keeping
  defensive skills such as vulnerability detection, and added CBRN datasets and
  post-training. No third-party evaluation mentioned.
- **Qwen3Guard** safety classifiers ([blog](https://qwenlm.github.io/blog/qwen3guard),
  [paper](https://arxiv.org/abs/2510.14276v1)) are the most documented part of Qwen's safety
  work.
- Public jailbreak write-ups against Qwen 3.5 Plus exist
  ([example](https://dev.to/dmitry_labintcev_9e611e04/qwen-35-plus-god-mode-5-stage-safety-bypass-full-attack-chain-2o7n)),
  a reminder to run the organisation's own adaptive tests.

## What this repo takes from these providers

| Observation | Here |
|---|---|
| Thin or absent vendor evidence | `review-evidence` records the gap; `review-design` should lean on Core and Extended packs and org evals |
| Open weights: guardrail updates never reach downloaded copies | Vet the exact weights and the controls you put around them (`gate-benchmark`, `app-benchmark`), not the vendor's API |
| Independent government evaluations contradict self-reports | Prefer independent or own measurement; `review-evidence` records provenance |
| Customer-led testing (Cohere) | The whole premise of this repo |
| garak as a pre-release scanner (NVIDIA) | `app-benchmark` corpus mode and `security-tool-benchmark` cover scanner-style testing; see the [promptfoo tutorial](../promptfoo-tutorial/) for a comparable tool |
