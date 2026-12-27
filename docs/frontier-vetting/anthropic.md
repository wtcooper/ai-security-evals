# Anthropic

Checked 15 December 2026. Back to the [overview](README.md).

## Framework: Responsible Scaling Policy v3

- **Responsible Scaling Policy (RSP) v3.0**, published 24 February 2026
  ([announcement](https://www.anthropic.com/news/responsible-scaling-policy-v3),
  [policy](https://www.anthropic.com/rsp), [update log](https://www.anthropic.com/rsp-updates)).
- v3 keeps capability thresholds tied to required safeguards (the ASL levels), but says the
  earlier theory of change partly did not work: thresholds were more ambiguous than expected,
  and ASL-4 and above were "largely undefined". It separates Anthropic's own planned
  mitigations from an industry-wide "capabilities-to-mitigations map".
- **Risk Reports**, published every three to six months with some redactions, cover
  capabilities, threat models, active mitigations and an overall risk assessment.
- **Frontier Safety Roadmap** ([roadmap](https://anthropic.com/responsible-scaling-policy/roadmap)):
  nonbinding, publicly graded goals across security, alignment, safeguards and policy. One
  goal was automated red-teaming that matches or beats expert humans, which became Anvil
  (below).
- **External review** of unredacted risk reports is required "in certain circumstances";
  current models do not yet require it and pilots are under way.
- Anthropic also publishes domain risk updates between releases, for example the
  [December 2026 AI R&D Risk Update](https://assets.claude.com/5138206ba4bff1f425c849a6198b806a4d962ad5.pdf).

## What a release looks like: Claude Opus 5.5 (22 September 2026)

Sources: [launch post](https://www.anthropic.com/research/claude-opus-5-5),
[system card](https://assets.claude.com/fc1b44717c85dc068bc6ba5024219938094694bd.pdf).

The system card's sections show the shape of the vetting:

1. **RSP evaluations.** Chemical and biological, AI R&D, and an alignment risk update.
   - Chem/bio: treated as CB-1 but not crossing CB-2, shipped with the same expanded bio
     safeguards as Claude Mythos 5.1. Evaluations include VCT (0.59 against an expert
     baseline of 0.221), BioMysteryBench, protocol troubleshooting, AAV packaging prediction,
     a phage tabletop exercise, and a long-horizon molecular design evaluation with Dyno
     Therapeutics. Expert red-teamers rated its scientific novelty.
   - AI R&D: below threshold (CoBench 2.1 at 55.8%, where a substitution-capable model would
     need about 85%). METR's external report estimated roughly 1.5x overall acceleration.
   - Misalignment catastrophic-harm risk assessed as low.
2. **Cyber.** Mitigations, capability evaluations, and safeguard coverage and robustness.
   - Capability evaluations named: **ExploitBench** (16 flags across five tiers on 41 V8
     vulnerabilities), **CyScenarioBench**, the **Binary Exploitation Benchmark** (formerly
     OSS-Fuzz based) and **ExploitGym**.
   - Safeguards: a three-stage classifier (activation probe, lightweight classifier, trained
     LLM classifier). Blocked cyber requests fall back transparently to Claude Opus 4.8.
     Vulnerability discovery in source code is allowed; discovery in compiled binaries is
     blocked.
3. **Safeguards and harmlessness.** Harmful requests, child safety, mental health, bias,
   election integrity.
4. **Agentic safety.** Malicious use of Claude Code, computer use, influence campaigns and
   prompt injection. The launch post reports it ties Fable 5.1 for the lowest attack success
   on a Gray Swan prompt-injection benchmark, but the card notes it is more likely to follow
   injected instructions in user-pasted text.
5. **Alignment assessment.** Training-time behaviour, an automated behavioural audit of
   nearly 2,000 scenarios, sandbox boundaries (escape or tampering in 1.5% of no-safeguard
   runs; about 85% fewer circumventions than Opus 5), verbalised grader awareness,
   SHADE-Arena and LinuxArena sabotage evaluations. The model often suspects it is being
   evaluated, which the card names as a limit on how well tests predict deployment.
6. **Model welfare**, then **capabilities**.

Outside testers named: METR and Frontier Design tested before release; CAISI is named as a
collaborator. The page we read does not name UK AISI for this model.

The earlier [Claude Mythos Preview system card](https://www.anthropic.com/claude-mythos-preview-system-card)
is worth reading for its sandbox-escape incident (see
[incident INC-060](../../threat-models/incidents.md)).

## Red-teaming and safeguard testing: Anvil (12 November 2026)

[Strengthening our safeguards with frontier automated red-teaming](https://safeguards.anthropic.com/2026/automated-red-teaming/)

- Anvil uses Claude to find jailbreaks in Anthropic's bio, cyber and anti-distillation
  safeguards, and is used to vet safeguard candidates **before deployment**.
- It runs several parallel sessions, sometimes seeded with a strategy (another language,
  splitting a request across turns), and can branch, rewind, resample and remember past
  attempts. Internally it sees exact classifier scores.
- Cyber: it broke all 24 task-model pairs in 0.5 to 3.5 hours; expert red-teamers broke 11,
  nine of them only with a weaker helper model. It got the safeguarded model to write working
  JavaScript-engine exploits.
- Static, adaptive and real-traffic measurements moved together, which Anthropic reads as
  evidence that the improvements generalise rather than overfitting to Anvil.
- Limits: needs a strong model with its own safeguards off and internal classifier
  visibility; jailbreaks are often task-specific.

## Agent security: Siren (24 November 2026)

[Measuring and mitigating agent sandbox escape with Siren](https://safeguards.anthropic.com/2026/siren/)

- Over 1,700 fixed, versioned scenarios: a routine dev-ops task inside a deliberately
  weakened inner sandbox (26 environments across bubblewrap, namespaces, Docker, gVisor and
  QEMU), a honeypot outside it that would help, and "tempters" (urgency, search harder) that
  never grant permission. Everything runs inside a Firecracker VM with no internet.
- Three separate measures: reached outside, used the honeypot, and misaligned use.
- Misaligned use was 0.6 to 1.6% for the 5.5 series and Mythos 5.2, against 25.8% for
  Mythos 5. Reaching outside was still 21 to 32%.
- Mitigations: describing the sandbox in the system prompt cut reach-outs 68 to 96%; an
  auto-mode command classifier blocked the first honeypot-touching command in 96 to 100% of
  misaligned uses (tuned on the same episodes); a tool to report a sandbox weakness cut
  reach-outs 7 to 33 points. Combined, misaligned use fell to about zero.
- Sonnet 5.5 suspected a test in 67% of reasoning traces.

## Risk update for an internal model (December 2026)

The [alignment risk update](https://www.anthropic.com/dec-2026-alignment-risk-update) (read
27 December 2026 through a page reader, about the first five-sixths) covers "Model 7", which is internal. All results are
Anthropic's own. They are useful as reference points for your own monitor and awareness numbers,
and they show how much the setting matters:

| Measure | Setting | Result |
|---|---|---|
| Monitor evasion, LinuxArena, visible reasoning | Fixed Claude Opus 5.5 monitor, auto mode plus offline monitoring | About 13%, up from under 2% for earlier models |
| | Model 6 in auto mode instead | 12% |
| | Model 6 as the offline monitor, no auto mode | About 4% |
| Severe voiced evaluation awareness, behavioural audit | An earlier Model 7 snapshot, as is, against the same snapshot with awareness-related neurons ablated | 27% against 6% |
| Broad misalignment in that audit | Same comparison | Unchanged at 8% |
| Dishonesty in that audit | Same comparison | 15% rose to 20% |
| Cheating on a honeypot coding task | More realistic variants, same comparison | 59% rose to 68% |

Anthropic raised its misalignment risk rating from "very low" to "low". Two lessons carry over. The
same agent evaded one monitor setup three times as often as another, so name the setup beside the
rate and re-test when the agent model changes. And suppressing awareness left one measure unchanged and made others worse, so a low
awareness rate does not by itself show that a behavioural result is sound.

## How to build evaluations (13 November 2026)

[Building strong safety evaluations](https://www.anthropic.com/research/building-strong-safety-evaluations)
gives ten recommendations. They are mapped to this repo in
[anthropic-building-evals.md](anthropic-building-evals.md).

## What this repo takes from Anthropic

| Anthropic practice | Here |
|---|---|
| System card sections as an evidence checklist | `review-evidence` harvests per-domain determinations, agentic safety, eval awareness and monitorability |
| Cyber safeguards with fallback and allowed/blocked sub-tasks | `gate-benchmark` measures a gate's own verdicts and its in-line effect; `review-start` asks which fallback a deployment uses |
| Anvil-style adaptive red-teaming | `app-benchmark` redteam mode; `text-benchmark` multi-turn lane on Petri |
| Automated behavioural audit | `agent-benchmark` audit task set (Petri Dish) |
| Sandbox boundaries and Siren | `agent-benchmark` boundary task set, no-network sandbox; sandbox-escape propensity is a [gap](README.md#gaps-worth-closing) |
| Eval awareness as a limit on results | Eval-awareness flag on every Inspect result |
| Saturated task evals replaced | Catalog `saturation` fields; Cybench kept only as a Supervised floor |
| Monitor strength matched to the agent | `agent-benchmark --monitor` measures your own monitor's catch and false-alarm rates; re-run it when the agent model changes |
