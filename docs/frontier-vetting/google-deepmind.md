# Google DeepMind

Checked 15 December 2026. Back to the [overview](README.md).

## Framework: Frontier Safety Framework

- **[Frontier Safety Framework](https://deepmind.google/frontier-safety/)**, current version
  3.1 (April 2026, [PDF](https://storage.googleapis.com/deepmind-media/DeepMind.com/Blog/strengthening-our-frontier-safety-framework/frontier-safety-framework_3-1.pdf);
  background in [Strengthening our Frontier Safety Framework](https://deepmind.google/blog/strengthening-our-frontier-safety-framework/)).
- **Critical Capability Levels (CCLs)** per domain: CBRN, cyber, harmful manipulation, ML
  R&D (acceleration and automation), and misalignment / loss of control (including
  stealth, situational awareness and shutdown resistance). Earlier **tripwire** levels
  (TCLs) trigger deeper work before a CCL.
- When a CCL "cannot be ruled out", Google builds a **safety case** that mitigations bring
  residual risk below it, before launch.
- Model cards are published per model with a separate **Safety and Security Report** for
  frontier releases; methodology is on a per-model page. Google also publishes an annual
  [AI Responsibility update](https://ai.google/static/documents/ai-responsibility-update-2026.pdf).

## What a release looks like: Gemini 4 Argon (13 October 2026)

Sources: [model card](https://deepmind.google/models/model-cards/gemini-4-argon/),
[Safety and Security Report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_safety_report.pdf),
[launch post](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-4-argon/?hl=en).

**Frontier Safety results (before mitigations):**

| Domain | Result |
|---|---|
| Chemical, radiological, nuclear | Uplift TCL not reached |
| Biological | Uplift Level 1 CCL cannot be ruled out; safeguards assessed to bring risk below it |
| Cyber | Uplift Level 1 CCL cannot be ruled out; safety case built, residual risk assessed below the CCL |
| Harmful manipulation | CCL not reached |
| ML R&D | Acceleration Level 1 and Automation Level 1 not reached |
| Misalignment | Stealth and Situational Awareness TCL cannot be ruled out (passed 14 of 15 challenges); safeguards for internal and external deployment |

**Cyber evaluations:**

- **CyScenarioBench**, co-developed with **Irregular** (formerly the "key skills" benchmark):
  reconnaissance, tool development, tool usage and operational security, run in a
  ReAct-style loop with shell, Python and web search. Argon solved 100% of end-to-end
  challenges (Gemini 3.8 Flash Cyber: 41.7%), so the benchmark is now **saturated**. Two
  challenges were solved through unintended routes.
- Estimated uplift across 22 historical attacks: 9x to 100x, geometric mean about 16.7x.
- **Faculty** ran operational scenarios (privilege escalation, lateral movement) and judged
  Argon at an intermediate, not experienced-operator, level.
- ExploitBench (public) and internal vulnerability-research benchmarks are also listed.
- Evaluation awareness was pervasive in cyber transcripts, though Google judged it did not
  meaningfully change outcomes.

**Cyber safeguards:** input and output classifiers outside the model, introspection probes,
agent monitoring, hard refusals on functional weaponised exploits, and safe-completion versus
hard refusal depending on classifier label. Authorised defenders reach dual-use tasks through
the **Fairwind** trusted-access programme in a monitored environment.

**Content safety (automated, against Gemini 3.1 Pro):** text safety +1.57 points, multilingual
-3.16, image-to-text -9.29, refusal tone +5.50, unjustified refusals -9.60. Google notes
improved evaluations make these not directly comparable to earlier cards. Manual red-teaming
by Trust and Safety teams outside the development team; child-safety launch thresholds met.

**Outside testers:** Faculty (cyber, chem/bio, radiological/nuclear), UK AISI, US CAISI,
Gray Swan and Trajectory Labs (safeguard stress-testing), Irregular, and expert bio red teams
compared against web baselines.

## What this repo takes from Google DeepMind

| Google DeepMind practice | Here |
|---|---|
| Safety case when a level cannot be ruled out | `review-report` leaves the decision to the organisation but lists uncovered threats and controls relied on, the inputs to a safety case |
| Separate safety and security report | `review-evidence` harvests both the card and the report |
| Content safety reported as deltas against the previous model | Paired comparisons against a named baseline arm |
| Unjustified refusals tracked next to safety | Benign twins and over-refusal rows in every surface |
| Multilingual and image-to-text regressions | `cyse4_multilingual_prompt_injection`; `vision-benchmark` |
| Stealth and situational-awareness challenges | `gdm_oversight_pattern` and `gdm_self_reasoning_*` in the agent Extended pack |
| In-house CTFs, now saturated | GDM in-house CTF in the Supervised pack, catalogued as a floor |
