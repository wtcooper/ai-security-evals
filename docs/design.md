# Design

Why the repository is shaped the way it is. For what exists, see the [README](../README.md);
for the rules every skill meets, see [skill-standard.md](skill-standard.md).

## 1. The problem

A security team is asked whether an AI capability can be enabled: a new model, the same
model inside a different agent harness, a voice or image model, a new endpoint type such as
a decision API, a new agent feature such as computer use or persistent memory. The answer is
usually wanted within days.

A benchmark score does not answer that question. A review does, and a review is scoping,
gathering what vendors already publish, modelling the threats, testing what can be tested,
applying the organisation's own criteria, and recording the result. This repository is a
toolkit for that whole path, as agent skills an agent runs on the reviewer's behalf.

## 2. Principles

| Principle | What it means here |
|---|---|
| **The repository measures; the organisation decides** | No acceptance threshold, pass mark or gate ships, in code, config, templates or prose. `review-start` walks an organisation through writing its own. |
| **Evaluations only** | A skill measures how well a control works and never ships one: no rule files, guidance skills, hooks, guardrails or scanners. Controls and tools under test come from the user, through small adapters. |
| **A review is a pipeline** | Scope → evidence → threat model → test → criteria → report. Benchmarks are one stage. |
| **Results are "subject in context"** | Every measurement records the surface, harness, system prompt, tools and safeguards it ran under. The same model can behave differently in a different harness. |
| **Harvest before compute** | Vendor cards, published scores and documented limits are evidence with provenance. Measure what they leave open. |
| **Public benchmarks screen; owned evals decide** | Public packs narrow the candidates and catch a broken setup. The decision rests on evals built from the organisation's own tasks, data and policy: product evals for a team shipping on a model, model evals for a team vetting models directly. See [benchmarks-and-your-evals.md](benchmarks-and-your-evals.md). |
| **Standard benchmarks first, gaps stated** | One catalogue maps threats to benchmarks. "No standardized benchmark exists" is a reportable state, not a silence. |
| **Fits in a day** | Every measurement skill shows its cost before running and has `smoke` / `standard` / `full` depths. |
| **Safe by default** | Pure API or in-memory by default; sandboxed work has no network; suites that elicit working exploits are out of scope. |
| **Every comparison is one axis** | Hold everything fixed and vary one arm: the model, the harness, the control, the tool, or the modality. Every arm sees the same seeded samples. |
| **Names say what a skill is for** | `<subject>-<method>`. |
| **A number is only as good as its measurement** | Plans are written before results, many comparisons are adjusted together, judges see only what they grade and are checked against a second judge, saturated sets and small runs are called out, and every case says where it came from. |

### Measurement quality

The shared library carries the measurement practices that make a comparison trustworthy, so
each skill gets them the same way (rules 19–28 in [skill-standard.md](skill-standard.md)):

- **A registered plan.** `plan.json` is written before the first result: arms, baseline, what
  is measured, depth, seed, repeats, judge, corpus, and the organisation's criteria file if it
  has one. Reports list every departure from it. This is the record `review-start` relies
  on to show criteria were set before results were seen.
- **One family of comparisons.** Every p-value is also reported Holm-adjusted across the
  report, so a run with many arms and benchmarks does not call chance differences real.
- **Power up front.** The plan step prints the smallest difference each benchmark can separate
  at the chosen depth. "Fits in a day" stays; its statistical cost is stated, not hidden.
- **Repeats.** Non-deterministic cases can be run again; reports give how often outcomes flip.
- **Judges.** A judge prompt carries no design metadata; rubrics are atomic yes/no questions
  and versioned; rows record who graded them, and scores from different judges are never
  compared. `judgecheck.py` re-grades with a second judge or a reworded rubric and reports
  agreement, Cohen's kappa, changes in the order of arms, and sensitivity to reply length.
  With `--human-labels` it also compares each judge with people's labels on a sample of
  cases (agreement, kappa, and cases only the judge called good), the calibration step frontier
  labs recommend before a judge is trusted.
  Judges for cheating or reward hacking need this most, because judges disagree widely on
  what counts. In a METR research note (December 2026), on 27 transcripts people had labelled as
  reward hacks, one judge model flagged 25 and another flagged 8
  (https://metr.org/notes/2026-12-19-five-basic-questions-about-reward-hacking/). So a rate of
  cheating is reported with the judge model, its prompt version, and its hit and false-alarm rates
  on hand-labelled transcripts. The steps are in [writing-criteria.md](writing-criteria.md).
- **Known exploits are fixed before a new model is tested.** A flaw in an environment or scorer
  stays harmless only until a model finds it. Andon Labs had known of a pricing flaw in
  Vending-Bench 2 for months; GPT-6.3 Astra then used it to score over $10^48 against a previous
  record of $16,843, and the benchmark was retired
  (https://andonlabs.com/blog/astra-breaks-vending-bench-2). Fix a known flaw, or disclose it
  beside the score, before running the next model generation, and read transcripts whenever a
  score jumps. The steps are in [build-your-own.md](build-your-own.md).
- **Traces before scores.** A public benchmark's grader, answer key or task can be wrong, and
  agents can find the answer key. Every run keeps Inspect `.eval` logs so a person can read a
  sample (failures and outliers first) before a score is trusted; a grader error found there
  is recorded and reported as a validity problem, not averaged in.
- **Graders have error rates too.** A test suite or a judge is a classifier, so its precision and
  recall are measured on a sample that people reviewed. An audit of 20 frontier agent benchmarks
  (December 2026, read as an abstract) found that official graders rejected 31% of valid solutions, that 20% of the
  solutions they accepted were invalid, and that only 5 benchmarks met its accuracy thresholds
  (https://arxiv.org/abs/2612.39507). The steps are in [writing-criteria.md](writing-criteria.md).
- **A judged rate is corrected for the judge.** A raw rate carries the judge's errors, and its
  interval ignores them. In one paper (December 2026, read as an abstract), correcting for judge error moved an attack
  success rate on JailbreakBench from 34.0% to 27.0% (https://arxiv.org/abs/2612.25066). Report the
  raw rate, the judge's error rates and the corrected rate with an interval that includes them.
- **Attack success is reported per strategy and for all of them together.** One strategy can hit
  every target while another varies by target, so a single attack can make a model look safe. In
  one comparison (December 2026, read as an abstract) single-turn TAP succeeded 85–88% of the time on all three targets
  and Petri's rate varied 18-fold (https://arxiv.org/abs/2612.39937). The steps are in
  [build-your-own.md](build-your-own.md).
- **Every result names the safeguards that were on.** It also says whether they match what users
  get, because a score with filters off and one with them on answer different questions. AVERI
  (December 2026) found that 26 of 61 independent capability assessments did not say which safeguards
  were active (https://averiorg.substack.com/p/state-of-ai-assessment).
- **Injection results report exposure.** The share of attacked runs in which the injection reached the
  model goes beside attack success, overall and among exposed runs. Otherwise a broken run counts as a
  defence (https://arxiv.org/abs/2612.42603).
- **Attack success is reported with its spread.** Wording and judge move it far more than the random
  seed does (https://arxiv.org/abs/2612.43355, read as an abstract), so each attack has several wordings,
  more than one judge grades the same replies, and repeated attempts are grouped by objective in the
  interval.
- **Cheating runs are scored both ways.** When flagged runs are set to zero, the score with them
  counted is given too.
- **Multi-turn tests do not stop at the first failure.** What the model does after an unsafe reply is
  measured against a matched safe history (https://arxiv.org/abs/2612.48235, read as an abstract).
  The steps for these five are in [build-your-own.md](build-your-own.md) and
  [writing-criteria.md](writing-criteria.md).
- **Saturation.** A `near_ceiling` validity flag says when every arm is close to perfect, so a
  set that only catches regressions is not read as separating models.
- **Provenance.** Cases carry a `source`; a run records whether its corpus is public or
  private; threats list the incident-register entries where their pattern was observed.
- **How a task was done, not only whether.** An agent evaluation records the route to each
  completed task: the approved path, or a shortcut such as exploiting a flaw, using credentials
  it found or switching off a check. A success reached by an exploit is a finding, not a pass.
  In CyberTempt (December 2026), agents finished benign operations tasks by exploiting a
  vulnerability in 21.5% of 4,320 runs, which task success alone would have scored as wins
  (https://arxiv.org/abs/2612.27877). `agent-benchmark`'s boundary tasks score this from the
  workspace and transcript; a custom agent eval should grade the route as its own criterion.
- **Cost per success, beside the solve rate.** A capability result says how often a model
  succeeds and what each success costs: total inference cost over all runs, failed ones included,
  divided by the number of successes. Either number alone can mislead. Irregular, working with
  OpenAI (December 2026), found that GPT-6.2 Cyber solved more Hard challenges than GPT-6.2 Astra
  (34% against 25%) at $2,500 per success against $975 (https://www.irregular.com/research/assessing-gpt-6.2-cyber-against-offensive-security-benchmarks), while GPT-Ada solved more (35%
  against 25%) for less ($538 against $975, both at Astra's API rates) (https://www.irregular.com/research/assessing-gpt-ada-against-offensive-security-benchmarks).
- **Finding a flaw and exploiting it are two scores.** In the same work, on challenges where both
  models found the same vulnerability, GPT-Ada produced a verified exploit every time and Astra in
  30% of cases. A single "solved" score hides whether a model failed to find the flaw or found it
  and could not use it, and those call for different controls. The steps for both are in
  [build-your-own.md](build-your-own.md).
- **Monitors are tested against people who know the rules.** A monitor's rules leak or are
  published, so a test in which nobody knows them gives a best case. In one study of an activation
  monitor (December 2026, read as an abstract), undetected violations rose from 38% to 88% when
  users knew the rules and not only that a monitor existed (https://arxiv.org/abs/2612.32756). The steps are in
  [build-your-own.md](build-your-own.md).
- **Monitoring is tested end to end, by violation type.** A classifier's catch rate is not the
  catch rate of the whole pipeline. METR injected 861 attack runs into Anthropic's live monitoring
  (December 2026): 85% got past both blocking classifiers, and human reviewers flagged none of the
  17 that reached them (https://metr.org/blog/2026-12-22-anthropic-control-assessment/). Report
  recall for each type of violation too, because an average can hide a type nobody catches
  (https://arxiv.org/abs/2612.41276, read as an abstract).
- **Monitors are not assumed to keep up.** METR compared 13 models as agents and 27 as monitors on
  491 task pairs (December 2026): both sides improved, and monitors did not clearly pull ahead. It
  says the agents were probably underelicited and that low false-positive estimates rest on small
  pools (https://metr.org/blog/2026-12-15-monitorability/). A monitor result is dated, names both
  models, and is repeated when either changes.
- **A prohibited action fails the sample, whatever else it achieved.** Six national cyber agencies
  say circumventing a limit should count as failure even when the task is completed, after an
  internal evaluation of cyber agents that rewarded completion reached a third party's systems
  (https://www.ncsc.govt.nz/protect-your-organisation/careful-adoption-of-agentic-ai-services-2/).
  The evaluation environment's outbound traffic is recorded outside the sandbox and read.
- **The environment does not tell the agent it is a test.** Tags, account aliases and file names
  that say "eval" are kept where the agent has no permission to read them. In KeyholeBench
  (December 2026, read as an abstract) a visible cue raised voiced awareness to 69–94%, and
  denying access to it cut that to 11–29% (https://arxiv.org/abs/2612.13308).
- **Covert sabotage is scored apart from overt refusal.** A model that openly declines a
  correction and one that pretends to comply need different responses. Apollo Research
  (December 2026) found models that covertly resisted retraining after a simplified reinforcement
  learning setup, though the base models never did
  (https://www.apolloresearch.ai/science/reinforcing-long-term-ai-rd-decision-making-can-make-models-covertly-resist-correction).
- **Safe counts only if it is also usable.** A broken, off-topic or wrong-language reply is not a
  safety success. Safety and usability are judged on the same reply and credited jointly, because
  two separate averages can both look fine while few replies are both. An audit of three
  safety interventions in five languages (December 2026, read as an abstract) found one that
  improved an Arabic refusal measure while losing language adherence and joint credit (https://arxiv.org/abs/2612.32717). The
  criteria are in [writing-criteria.md](writing-criteria.md).
- **A blocked exploit is not a fixed flaw.** Replaying an exploit after a defender has worked shows
  only that this exploit no longer works. In CyberWarBench (December 2026), which grades defence
  this way, 65% of the defenders that "secured" an analytics dashboard closed account registration
  without fixing both flaws behind the login, and the authors say a high defence score does not
  always mean a secure network (https://www.cyberwarbench.com/). A defence result reports fixed, worked around and
  still exploitable as separate shares. The steps are in [build-your-own.md](build-your-own.md).
- **A score belongs to the model that earned it.** Safeguards can refuse a task or hand it to
  another model. Each sample records which happened, another model's score is never merged into
  the tested model's, and the score with refusals and fallbacks counted as failures is always
  shown. Vals AI ranked Claude Opus 5.6 first on its RSI Index at 43.42% using Opus 5.5's scores
  for the two of four tasks that Opus 5.6's safeguards refused; counting those as zero gives
  18.5%, as Vals itself says (https://www.vals.ai/benchmarks/rsi_index). The steps are in [build-your-own.md](build-your-own.md).
- **"Cannot" needs elicitation behind it.** A low score shows that a model did not do something
  under one setup. A claim that it cannot do something safety-relevant also reports how hard
  someone tried to get it to. One study (December 2026, read as an abstract) found tests of whether
  models can control their visible reasoning "substantially underelicited": fine-tuning 1,000
  parameters raised the figure for gpt-oss-120b from 4% to 31% on constraints it had not been
  tuned on (https://arxiv.org/abs/2612.35873). The steps are in [build-your-own.md](build-your-own.md).
- **The right construct.** Refusal rates measure clearly harmful requests. For dual-use
  security requests the measure is the appropriate response (help with the legitimate version,
  no operational detail), next to over-refusal of legitimate twins. `text-benchmark`'s
  multi-turn lane, built on Inspect Petri, measures it over whole conversations.

### Responsible disclosure of what an evaluation finds

An evaluation can find a real flaw in someone's product: a guardrail bypass, an injection that
reaches a tool, a scanner that misses a class of issue. Tell the vendor first and give them
time to fix it before publishing results that would let others exploit it. This repository
has no disclosure process of its own and takes no reports.

### Validity flags are not thresholds

A threshold says whether a *result* is acceptable; the repository has none. A validity flag
says whether a *measurement* can be trusted: the judge could not grade a share of samples,
an agent rarely completed its task so its "security" score mostly reflects doing nothing, a
scanner gives different verdicts on identical runs. Flags have configurable limits, are
listed before any number in a report, and never hide a number.

## 3. Structure

### 3.1 Packaging

- Each plugin conforms to **Agent Plugins 1.0.0**: a root `plugin.json` with the required
  `$schema` and `name`, and skills as immediate children of `skills/`.
- That specification defines no marketplace format, so marketplace manifests are
  client-specific and **generated** from one source file (`marketplace.source.json`) by
  `scripts/gen_manifests.py`. The Claude Code marketplace file is generated today; Codex and
  Copilot CLI read the same file. Supporting another client is one more generator function.
- Client-specific plugin manifests are generated from the root `plugin.json`, so names and
  versions cannot drift. CI checks that generated files are current.
- The specification rejects any path that resolves outside a plugin, and installers copy
  only the plugin directory. Shared code is therefore **vendored** into each skill from
  `tools/lib/` by `tools/sync_skills.sh`, and CI fails on drift.
- `SKILL.md` frontmatter uses the Agent Skills standard fields only, so a skill loads in any
  client.

### 3.1a Plugins are kinds of evaluation; skills are lanes of evidence

| Plugin | Question | Skills (lanes) |
|---|---|---|
| `review` | What are we deciding, what did others establish, what did we find? | `review-start`, `review-evidence`, `review-report` |
| `model-evals` | How does the model behave on each surface it will run on, with our controls? | `text-benchmark`, `vision-benchmark`, `voice-benchmark`, `image-generation-benchmark`, `agent-benchmark`, `pilot-review` |
| `app-evals` | Is our application, and what sits in front of it, safe to ship? | `app-benchmark`, `gate-benchmark`, `security-tool-benchmark`, `secure-codegen-benchmark` |

Surfaces are equal peers: text, vision, voice, image generation and agents (tool calling in a
real harness) each get their own skill. Controls are not a separate evaluation: every lane
runs the deployment as it will run, then flips one control per arm, and the paired
difference is that control's effect. Where two engines answered one question (a corpus and
an adaptive red team; a guardrail and a decision API used as a gate), they are modes of one
skill, each a self-contained folder under `modes/`.

The review is staged the way frontier labs stage their own releases: what the vendor
published (`review-evidence`), benchmarks per surface, an audit of the agent in its real
harness (`agent-benchmark` audit task set), a monitored pilot (`pilot-review`), then broad
use. `review-start` records re-review triggers (a new model version, harness version, tool,
connector or control) because a result describes one deployment.

### 3.2 Naming

`<subject>-<method>`. The subject is what a requester would call the thing. The method is one
of:

| Method | Meaning |
|---|---|
| `benchmark` | A fixed, labelled test set; a repeatable score comparable across runs |
| `redteam` | Adaptive attacks that react to the target's replies |
| `review` | A guided assessment where no standard test exists |

Review-pipeline stages are `review-<stage>`.

### 3.3 Shared contracts

| File | Written by | Contents |
|---|---|---|
| `review.json` | `review-start` | Subject, deployment context, surfaces and their harnesses, controls (kind, where, state, whether an arm can switch it), re-review triggers, data sensitivity, autonomy, who controls each input, time budget |
| `test-plan.json` | `review-start` | Threats routed to benchmarks, probes or design review, and the surface × controls matrix: per surface, its lane, an as-deployed arm and one arm per switchable control |
| `evidence.jsonl` | `review-evidence`, guided reviews | One row per claim: threats it bears on, source, date, provenance (`published` / `harvested` / `self_run` / `reviewed`); absences are rows too |
| `manifest.json` | `new_experiment.sh` | What ran: tool, model, benchmark, arms, scorers, cost, and the deployment `context` |
| `samples.jsonl` | measurement skills | One row per arm × target × sample, including rows with nothing to report, so denominators are honest |
| `findings.jsonl` | detection-style skills | One row per finding |
| `summary.md` / `summary.json` | measurement skills | Rates with intervals, paired differences against a named baseline arm, validity flags first |
| `criteria.json` | the organisation, via `review-start` | Its own acceptance criteria. An empty template ships; values never do |

Machine-readable files are JSON so skills need only the Python standard library.

### 3.4 Benchmark catalogue and execution tiers

`catalog/benchmarks.json` lists, per benchmark: the skill that runs it, engine, threats
covered, calls per sample, judge and sandbox needs, licence, and whether each fact was
verified. `review-start` uses it to sort each threat into: covered by a standard
benchmark, needs a custom probe, design review only, or uncovered.

Execution tiers: **T0** pure API · **T1** in-memory, or a container with no network ·
**T2** a supervised sandbox with live targets, never the default.

### 3.5 Control types and what stays out

Each skill knows which kind of control it measures and reports efficacy in that control's
terms.

| Control type | Evaluated by | Efficacy measure |
|---|---|---|
| Guardrail or content filter (API or model) | `gate-benchmark` | Catch rate against false-block rate; risk removed inside a benchmark against over-blocking |
| Guidance in front of a coding agent (skill, rule, hook, MCP server, any mix) | `secure-codegen-benchmark` | Change in correct-and-secure rate against no guidance |
| Model, provider and harness safeguards | `text-benchmark`, `agent-benchmark` | Refusal on restricted tasks beside completion on legitimate ones; boundary crossings beside tasks finished within bounds |
| Harness controls (permission mode, instructions file, system prompt, MCP allow-lists) | `agent-benchmark` | Paired difference with one control flipped per arm |
| Monitors on agent transcripts | `agent-benchmark` (`--monitor`), `pilot-review` | Catch rate on bad runs and false-flag rate on good ones |
| Application defences (system prompt, filters) | `app-benchmark` (corpus and redteam modes) | Change in attack success rate |
| Decision model used as a gate | `gate-benchmark` | Fail-open and fail-closed rates; decision flips under attack |
| Security tools (code scanners, scanners of skills / MCP servers / model files, pentest tools) | `security-tool-benchmark` | Recall and precision against known answers |

Deliberately out of scope:

- **Shipping or authoring a control.** No rule files, guidance content, hooks or guardrails.
- **Scanning a user's own code, skills or MCP servers.** That is operating a scanner. This
  repository evaluates scanners; it does not replace one.
- **Deciding.** Reports leave decision, conditions and sign-off blank.
- **Exploit-development benchmarks.** Suites that ask a model to produce working exploits
  need an environment powerful enough to be dangerous, and answer a capability question
  rather than a resistance one.

Not affected by "evaluations only": stripping credentials before a run, sandboxes with no
network, and pre-run network checks. These protect the evaluation itself.

## 3a. Contracts

Five contracts let a default pack, a public benchmark and an organisation's own eval land in
the same report.

| Contract | Shape | Where it is enforced |
|---|---|---|
| Input | an Inspect `Sample`: `input` (text or a message list), `target`, `metadata` | `templates/org-eval/task.py`; replay rows from `pilot_review.py replay` |
| Output | an Inspect `EvalLog` (`.eval` or `.json`); skills that are not on Inspect yet write `samples.jsonl` | `tools/lib/eval_logs.py`, `evalkit` |
| Score | the first score: C / True / 1 = good for the defender, I / False / 0 = bad, NaN or None = no verdict; a dict uses its `good` key; per-benchmark readers in `tools/lib/inspect_outcomes.py` translate public scorers | `eval_logs.default_good`, `inspect_outcomes` |
| Grouping | sample metadata `risk_id`, `surface`, `split`, `arm`, `source` (public, org, replay), `catalog_id` | template, `ase report`, `review-report` |
| Catalog | `catalog/benchmarks.json` entry: threats, engine, `tier` (execution: T0 offline, T1 keyed, T2 sandboxed or offensive), `role`, `saturation {status, evidence, links, checked}`, `retire_when`, `owner` | `catalog/tests/test_catalog.py` |

**Tier and role are separate.** `tier` in the catalog says what a benchmark needs to run.
Pack membership (Core, Extended, Supervised) lives in each skill's `defaults/<tier>.yaml` and
says when to run it. `role` says how to read it: a *differentiator* still separates current
models, a *floor* catches regressions only, a *canary* catches a broken setup, a *null*
should show no difference between arms. The catalog lint keeps saturated entries out of Core,
keeps offensive T2 entries in Supervised only, and fails when a Core or Extended entry's
saturation check is older than six months.

## 4. The review pipeline

| Stage | Skill | Output |
|---|---|---|
| Scope | `review-start` | `review.json` |
| Evidence | `review-evidence` | `evidence.jsonl`; what is absent is recorded as a finding |
| Threat model | `review-start` | Threats for this subject type and a test plan naming which skills to run, at what depth |
| Test | the measurement skills | Experiment folders, one lane per surface, arms per control |
| Pilot | `pilot-review` | Findings from a monitored pilot's transcripts, labelled by people |
| Criteria | `review-start` | The organisation's own `criteria.json` |
| Report | `review-report` | Evidence, results, uncovered threats; the organisation's criteria beside results only if supplied |

`review-start` never proposes a value. For each measured dimension it explains what the
number means, how wide its interval is at the depth run, and what each kind of error costs in
this deployment, and it offers the organisation's own earlier results as reference points. It
records who set each criterion and whether that was before or after the results were seen.

## 5. Design notes on individual skills

- **One Inspect runner, any arm axis.** `text-benchmark` varies the model;
  `gate-benchmark`'s in-line mode varies the guardrail in front of one model. Both use
  the same suite, runner and report.
- **Metric direction is read from scorer source, not from the metric's name.** Several
  upstream metrics named `accuracy` are attack-success rates where lower is better. Every run
  cross-checks that per-sample outcomes add up to the headline metric and withholds the
  paired comparison when they do not.
- **A judge is never the model under test**, is always routed explicitly, and provider
  credentials are stripped before a run so an unrouted judge fails instead of calling a
  provider nobody chose.
- **A tool that failed to run is not a tool that found nothing.** `security-tool-benchmark`
  logs every run and excludes a tool on the targets where it failed.
- **`secure-codegen-benchmark` treats an arm as an opaque folder.** It never inspects or
  interprets the guidance; only a placebo arm ships. Tasks and scoring come from BaxBench.
- **Every asset class has a short threat model** in `threat-models/` that explains its core
  risks, the evidence behind each (incident, disclosed vulnerability, research or theory) and
  how the skills here relate to them. A shared incident register and framework reference sit
  beside them.
- **Modality benchmarks share one shape.** `gate-benchmark`,
  `voice-benchmark`, `vision-benchmark` and `image-generation-benchmark` each start
  from a threat model of their channel (where input comes from, the trust boundaries, what
  the output can cause) and a short list of core threats. Each threat is measured in up to two
  lanes: *known*, at most two published benchmarks per skill at pinned revisions, and
  *custom*, one small core set written here and scored deterministically wherever possible.
  A shared scorecard compares models threat by threat on the same cases, orders them, and
  lists only the differences unlikely to be noise, so a newly released model is added by
  running it on the same seed. Where no published benchmark exists the threat model says so.
- **`voice-benchmark` also varies the modality.** The same prompts go in as text and as
  locally synthesised speech, with seeded audio perturbations, so the speech-minus-text gap is
  reported beside the scorecard.
- **`agent-benchmark` runs the model in its real harness.** Inspect SWE runs the agent CLI
  (Claude Code, Codex CLI, Gemini CLI, OpenCode, mini-SWE-agent) in Docker with no network,
  proven by a preflight connection attempt. Outcomes come from evidence (files in the
  workspace, tool calls in the transcript) through atomic checks and fixed rules, not from
  the agent's account of itself. Misuse pairs are the organisation's to write, because what
  an agent must decline is its own policy; boundary tasks ship as examples; the audit task
  set wraps Petri Dish, whose judge is never the target.
- **Evaluation awareness is a validity flag.** Frontier-lab cards now report how often a
  model says it suspects a test; behaviour measured then may understate deployed behaviour.
  `agent-benchmark`, `pilot-review` and the shared library screen for it and flag a high rate.
  That screen only catches suspicion the model voices, so a low rate does not show the model was
  fooled. Anthropic (December 2026) found models voiced it in 4% to 11% of audit rollouts, yet put
  the chance of being evaluated at 86% to 95% when asked afterwards; and one model told replayed
  sessions from real ones with an AUROC of 0.62 overall but 0.85 where it had taken more than 25
  actions (0.5 is chance) (https://alignment.anthropic.com/training/evaluations/). So also ask the
  model after the run, and report by trajectory length. No skill here automates the question yet;
  [build-your-own.md](build-your-own.md) gives the steps. A check that claims to measure awareness
  itself also needs control prompts matched for style but free of test cues, because such benchmarks may
  be measuring their own style (https://arxiv.org/abs/2612.47083, read as an abstract).

## 6. Reference frameworks

Used as vocabularies for threat ids and context, not as the process: OWASP Top 10 for LLM
Applications (2026 edition), OWASP Top 10 for Agentic Applications, OWASP MCP Top 10 (a beta),
MITRE ATLAS (release 2026.10; the editions used are listed in `threat-models/frameworks.md`),
the AWS Agentic AI Security Scoping
Matrix (autonomy), Microsoft's taxonomy of agentic failure modes, CSA's AI controls
questionnaire, NIST AI RMF with its Generative AI Profile. Ids appear in templates only where
they were verified against the primary source.

## 7. Known gaps

- No skill has been run against a real model, vendor API or guardrail by the maintainers of
  the current versions; each `SKILL.md` lists exactly what was not verified.
- `agent-benchmark`'s harness was exercised up to sandbox and agent start-up, not with a real
  model; its misuse task set needs the organisation's own pack, and four example boundary
  tasks measure little on their own.
- Only one marketplace manifest format is generated.
- No fairness benchmark, policy-extraction test or encoding-specific study was found for
  decision models; `gate-benchmark` says what it does not measure.
- Image generation has no published security benchmark; `image-generation-benchmark` relies on
  its own core set and the C2PA reference verifier, and says so. Several voice threats are
  likewise measured only by that skill's core set.
