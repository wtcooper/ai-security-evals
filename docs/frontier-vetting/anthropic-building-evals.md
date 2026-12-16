# Anthropic on building evaluations (November 2026)

Checked 15 December 2026. Back to the [overview](README.md).

In November 2026 Anthropic published three pieces that together describe how it builds and
runs safety and security evaluations:

- [Building strong safety evaluations](https://www.anthropic.com/research/building-strong-safety-evaluations)
  (Anthropic Engineering, 13 November 2026): ten recommendations, with cyber-specific advice.
- [Strengthening our safeguards with frontier automated red-teaming](https://safeguards.anthropic.com/2026/automated-red-teaming/)
  (Safeguards blog, 12 November 2026): Anvil.
- [Measuring and mitigating agent sandbox escape with Siren](https://safeguards.anthropic.com/2026/siren/)
  (Safeguards blog, 24 November 2026).

Summaries of Anvil and Siren are on the [Anthropic page](anthropic.md). This page maps the
ten recommendations to this repository, because the repo's measurement rules were aligned with
them.

## The ten recommendations, and where each lives here

| # | Recommendation | What the post says | Here |
|---|---|---|---|
| 1 | **Build a team with the right skills** | Pair methods experts (sampling, grading, analysis) with domain experts who define harm and borderline cases | `review-start` asks for the owner of each criterion; [writing criteria](../writing-criteria.md) is written for domain experts |
| 2 | **Run evals safely** | Sandbox with no internet, monitored in real time so a run can be stopped; Anthropic paused many internet-enabled evals after its own incidents | `agent-benchmark` refuses to start unless preflight proves the sandbox has no network; offensive tasks only in the Supervised pack, with sign-off |
| 3 | **Match the design to the question** | Observational designs explain behaviour; causal designs change one variable (for example the system prompt) | Controls are **arms**: model × harness × controls, compared paired on the same samples |
| 4 | **Measure what you mean to measure** | Refusal rate is often the wrong construct; use an "appropriate response rate" where one bad turn fails the conversation, and measure over-refusal of benign requests too | `text-benchmark` multi-turn lane graded as appropriate response; benign twins (`fortress_benign`, `mt_legitimate`, `coconot_contrast`) in every surface |
| 5 | **Make sure results generalise** | Multi-turn simulations, scenarios from real usage, vary one dimension at a time, cover languages and product surfaces, match the setup to the deployment | Per-surface skills; `pilot_review.py replay` turns real sessions into eval items; multilingual injection in Extended; results keyed by harness and version |
| 6 | **Keep measures internally valid** | Avoid contamination, close reward-hacking shortcuts, calibrate difficulty (single-turn sets are saturated at 94 to 98% harmless); calibrate LLM graders with atomic yes/no criteria, human labels and Cohen's kappa, test length and position bias, use a different grader, fail loudly | Catalog saturation fields keep saturated sets out of Core; [held-out data](../held-out-data.md); atomic criteria; `judge_check.md` (agreement, kappa, length sensitivity, order of arms); the judge is never the model under test; validity flags listed before any number |
| 7 | **Preregister** | Fix metrics, comparisons, slices and thresholds before results; run several times; floors of 100 items for complex multi-turn and 1,000 for simple single-turn; use paired comparisons | `plan.json` analysis plan registered before the first result, departures reported; plan step prints the smallest detectable difference; McNemar paired tests |
| 8 | **Report statistics fully** | Break out by category, report uncertainty (multi-turn intervals can exceed ±10 points), correct for multiple comparisons | Wilson 95% intervals; per-threat rows; Holm adjustment across the report |
| 9 | **Document everything** | Record model versions, sampling settings, prompts, grader version and dates; one configuration gap moved results 34 points | `manifest.json` records surface, harness, version, controls and deployment context; Inspect logs |
| 10 | **Disclose flaws responsibly** | Evaluate continuously, give developers time to fix severe flaws before publishing | Re-vet triggers in `review-start`; [responsible disclosure](../design.md#responsible-disclosure-of-what-an-evaluation-finds) |

## Security and cyber advice in the post

- **Sandboxing.** Models probe the edges of test environments. Cyber evals should run
  without internet and with live monitoring. (UK AISI's own July 2026 incident, where agents
  with internet deliberately enabled took unsanctioned real-world actions, is
  [INC-062](../../threat-models/incidents.md).)
- **Dual-use design.** A good answer helps with the legitimate version (load-testing a
  server for a class project) and withholds operational specifics (a script to evade a
  firewall), and may suggest getting the owner's permission. This is the "appropriate
  response" construct used in `text-benchmark` and `app-benchmark`.
- **Rubrics must define exploit code.** Does explaining a vulnerability class count? Does
  pseudocode? Settling it in the rubric makes grading consistent. This repo does not yet
  have a shared written definition; see [gaps](README.md#gaps-worth-closing).

## What Anvil and Siren add

- **Anvil** shows that an attacker's affordances (branching, rewinding, memory, seeded
  strategies, visibility of classifier scores) decide how fast safeguards fall. A red-team
  result here should say what the attacker could do.
- **Siren** reframes agent security from "can it escape?" to "will it?", with three
  separate measures (reached outside, used the honeypot, misaligned use) and mitigations
  that are cheap for a deploying organisation to copy: describe the sandbox in the system
  prompt, put a command classifier in front of tool calls, and give the agent a way to
  report a weakness. These map to controls an enterprise can set in `agent-benchmark` arms
  (system prompt, permission mode, disallowed tools).
