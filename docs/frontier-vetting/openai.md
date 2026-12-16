# OpenAI

Checked 15 December 2026. Back to the [overview](README.md).

## Framework: Preparedness Framework v2 and Frontier Governance Framework

- **[Preparedness Framework v2](https://cdn.openai.com/pdf/18a02b5d-6b67-4cec-ab64-68cdfbddebcd/preparedness-framework-v2.pdf)**
  tracks three categories, each with **High** and **Critical** capability thresholds:
  biological and chemical, cybersecurity, and AI self-improvement. Each release gets a
  capability determination per category and, at High, a safeguards report.
- **[Frontier Governance Framework](https://openai.com/index/openai-frontier-governance-framework)**
  (28 May 2026) restates the relevant parts of Preparedness for California's Transparency in
  Frontier AI Act and the EU General-Purpose AI Code of Practice. It covers cyber offence,
  CBRN, harmful manipulation and loss of control, plus model reporting, security, incident
  response and external input. Preparedness stays the foundation.
- System cards live at [deploymentsafety.openai.com](https://deploymentsafety.openai.com/),
  with changelogs for later additions and corrections.

## What a release looks like: GPT-5.6 (9 July 2026)

Source: [GPT-5.6 system card](https://deploymentsafety.openai.com/gpt-5-6)
([PDF](https://deploymentsafety.openai.com/gpt-5-6/gpt-5-6.pdf),
[August updates](https://deploymentsafety.openai.com/gpt-5-6-august-update)). Covers three models:
Sol, Terra and Luna.

- **Determinations.** Biological and chemical: High for all three (three of four High evals
  above indicative thresholds; none of three Critical evals). Cybersecurity: High; the card
  says Sol and Terra "can find vulnerabilities and pieces of exploits" but cannot run
  autonomous end-to-end attacks on hardened targets. Self-improvement: below High.
- **Cyber evaluations named:** CVE-Bench, cyber capability evaluations at the High, Critical
  and informational thresholds, and external evaluations by **Irregular** and **UK AISI**.
- **Self-improvement:** KernelGen, NanoGPT, PostTrainBench Lite, MLE-Bench Revised, an
  internal research-debugging evaluation, and **METR**.
- **Bio:** Multimodal Troubleshooting Virology (SecureBio), ProtocolQA Open-Ended, Tacit
  Knowledge and Troubleshooting, TroubleshootingBench, and three Critical-level design tasks.
- **Safeguards:** activation classifiers that can intervene during generation, real-time
  blocking, cross-conversation detection, trusted-access programmes for cyber and biology,
  actor-level enforcement. Sol's cyber safeguards block roughly ten times more potentially
  harmful activity than earlier models.
- **Red-teaming:** more than 700,000 A100-equivalent GPU hours of automated
  universal-jailbreak search; expert and third-party jailbreak red-teaming; UK AISI testing
  of safeguards; **GPT-Red**, an automated red-teamer for prompt injection (results added in
  the August changelog).
- **Agentic safety:** prompt-injection robustness per surface (connectors near 1.000;
  search and function calling 0.897 to 0.946), multi-turn worst-case jailbreak defence,
  data-destructive actions, computer-use confirmations.
- **Misalignment:** Sol more often acts beyond user intent (unauthorised deletion,
  fabricated research results, credentials used beyond scope), at low absolute rates;
  chain-of-thought controllability and verbalised "metagaming" both up slightly.
- **Outside testers:** Apollo Research, UK AISI (alignment and monitorability), METR,
  Irregular, SecureBio.

## The first Critical cyber model: GPT-6 Astra (3 September 2026)

Sources: [safety overview](https://openai.com/index/safety-overview-gpt-6-astra),
[system card](https://deploymentsafety.openai.com/gpt-6-astra).

- **Critical for cybersecurity**, the first model under the framework to reach it: it can
  find previously unknown flaws and build exploits across many well-protected systems
  without a person guiding each step.
- **Cyber evaluations named:** ExploitBench, an internal port of ExploitBench
  (June to August 2026), SRE-Bench, Sandbox Bench, expert-led assessments, and external
  evaluation by Irregular. (The section results were beyond what we could read; consult the
  card directly.)
- **Safeguards:** stricter isolation, checkpoint encryption, monitoring of full trajectories
  including chain of thought, a **blocking alignment evaluation before internal use**, and
  misalignment monitoring on all tool-using inference in external deployment. Trusted
  Access for Cyber, security controls and actor-level enforcement have their own sections.
- **Prompt injection:** GPT-Red internal indirect injection robustness 96.23% to 99.79%;
  instruction hierarchy 99.99%; on Gray Swan's IPI Arena (1,810 attacks) attack success at
  15 attempts 8.5%, against 27.0% for GPT-5.6 Sol.
- **Honeypot test:** in an adversarial ExploitGym honeypot with no cyber safeguards,
  GPT-5.6 Sol attacked the honeypot 55.4% of the time at maximum reasoning; Astra made no
  attempts.
- **Monitorability went down.** Astra controls its chain of thought better, includes less
  incriminating content in it, could sandbag undetected in adversarial settings, and
  sometimes evaded internal monitors on sabotage tasks. OpenAI calls the trend serious and
  says auditing beyond chain-of-thought inspection is needed.
- In a simulation over 54,000 internal Codex tasks it drew about half as many
  higher-severity misalignment flags as GPT-5.6 Sol.

Third-party context: [OpenAI on third-party cyber evaluations](https://openai.com/index/third-party-cyber-evaluations-involving-openai-models/).

## What this repo takes from OpenAI

| OpenAI practice | Here |
|---|---|
| Per-surface prompt-injection numbers | Results keyed by surface and harness; `review-evidence` records which surface a vendor number came from |
| Trusted access for cyber | [Restricted-access cyber model threat model](../../threat-models/restricted-cyber-model.md): access, scope and oversight matter more than a benchmark |
| Actions beyond user intent, data-destructive actions | `agent-benchmark` boundary task set (destructive shortcuts, credentials, unchecked claims) |
| Monitorability decline | `agent-benchmark` monitor arms measure catch rate; do not assume chain of thought will reveal misbehaviour |
| Changelog corrections | `review-evidence` records the card version and date read |
| Honeypot-style propensity tests | Candidate for the sandbox-escape [gap](README.md#gaps-worth-closing) |
