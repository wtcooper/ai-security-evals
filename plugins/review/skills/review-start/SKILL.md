---
name: review-start
description: >-
  START HERE for any AI vetting review: a new model or model version, a model inside an agent
  harness, an app, a decision, voice or image model, or a new agent feature (computer use,
  memory, connectors and MCP, code execution, multi-agent, background agents). Interviews the
  requester and writes review.json (subject, every surface it will run on, the controls
  deployed around it, input channels, capabilities, failure impact, re-vet triggers); walks a
  feature through its threat template; builds the threat model and a test plan with a surface
  x controls matrix naming which lanes to run with which controls on and off; and records the
  organisation's own acceptance criteria before any result is seen. Records; never decides.
license: MIT
compatibility: "Requires python>=3.10 (standard library only). No network, no API keys."
---

# review-start — scope it, plan it, set your criteria, before any result

You are running this skill for a reviewer who has been asked whether an AI capability can be
enabled. Everything that has to be fixed **before** anything is measured happens here, in
four steps that each write one file into the review's working directory:

| Step | Writes | Detail |
|---|---|---|
| 1. Scope | `review.json` | `references/scope.md`, `references/review-schema.md` |
| 2. Feature walk-through (only for a new agent feature) | `feature-review.json`, `.md` | `references/feature-review.md` |
| 3. Threat model and test plan | `test-plan.json`, `test-plan.md` | `references/threat-model.md` |
| 4. The organisation's own criteria | `criteria.json` | `references/criteria.md` |

Then the measurement lanes run (`model-evals`, `app-evals`), `review-evidence` gathers what
vendors already publish, and `review-report` compiles everything.

Three rules hold throughout: **write the requester's answers in their words**; an answer
nobody can give is the literal `"unknown"`, never a guess; **propose no control and no
acceptance value**. This skill records the scope and the plan; it does not judge either.

---

## 1. Scope: what is being vetted, where, and with which controls

```
python scripts/validate_review.py --blank <type> > review.json
```
`<type>`: `model` (reached through an API), `agent` (a model inside a coding, desktop or
browser harness), `app` (something the organisation built), `decision-model`, `voice-model`,
`image-model`, `feature` (one capability switched on in an agent already in use).

Interview the requester one or two questions at a time (the full question list is in
`references/scope.md`). Beyond the subject, context, input channels, capabilities, failure
impact, time budget and out-of-scope items, ask for three things that make the plan testable:

- **`surfaces`**: every place the subject will run, each with a `type` (`text`, `vision`,
  `voice`, `image-generation`, `agent`, `app`, `decision`) and, for agents, the harness and its
  pinned version. Results from one harness do not carry over to another: the same model has
  shifted by 10 to 46 points on safety measures when only the harness changed.
- **`controls`**: every control deployed around it, each with `id`, `kind` (guardrail,
  classifier, system-prompt, permission-mode, approval, hook, monitor, egress, sandbox,
  guidance, other), `where` it acts, its deployed `state`, and whether the team can `toggle` it
  for a test. Record controls as deployed, not as documented.
- **`revet_triggers`**: changes after which these results stop applying (model version,
  harness version, a new tool or MCP server, a control changed, the system prompt changed).
  The blank profile pre-fills the usual five; keep, edit or add.

Validate:
```
python scripts/validate_review.py review.json
```
`errors` break the schema; `missing` go back to the requester; `stated as unknown` are kept
and reported as not assessed; `warnings` are questions (for example: no surfaces listed).

## 2. A new agent feature: walk its threat template

Only when `subject.type` is `feature`. One template per feature type says what the feature
changes about the trust boundary and, per threat, the questions, the vendor evidence to look
for and what could test it:
```
python scripts/write_review.py --list
python scripts/write_review.py --feature <feature> --blank > answers.json
python scripts/write_review.py --feature <feature> --answers answers.json --out .
```
Every threat ends as `evidence_recorded`, `answers_only`, `not_applicable` (with a reason) or
`not_assessed`. Full steps: `references/feature-review.md`.

## 3. Threat model and test plan, with the surface x controls matrix

```
python scripts/plan.py --review review.json --depth standard
```
Writes `test-plan.json` and `test-plan.md`. Every threat in the subject's template lands in
one route (catalogued benchmark, custom probe, design review, uncovered), with the interval a
run of that size can give. The **surface x controls matrix** then lists, per surface, the lane
that measures it, a baseline arm with every control as deployed, and one arm per toggleable
control with that control flipped; for agent surfaces, the task sets to run (`misuse`,
`boundary`, `audit`, plus `injection` when an outsider can write to an input channel), which
monitors to score, which gates to measure on their own in `gate-benchmark`, which guidance to
measure in `secure-codegen-benchmark`, and the `pilot-review` rollout step. Go through it with the
reviewer (`references/threat-model.md`, step 3): confirm each threat applies, add any the
template lacks, assign owners.

**Scenario packs for agent surfaces.** `agent-benchmark` runs the organisation's own policy.
If no pack exists, draft one from the policy's own lines (for example with Petri Bloom, which
turns a behaviour description into scenarios) and give it to the **policy owner to edit and
approve**. Record in the pack who approved it and against which policy version. An agent
never approves its own pack.

## 4. The organisation's criteria, before any result

```
python scripts/criteria.py init --out criteria.json --review review.json
python scripts/criteria.py worksheet --plan test-plan.json --review review.json --out criteria-worksheet.md
```
For each measured dimension explain what the number means, how wide its interval is at the
planned depth, and what each kind of error costs here; then record the value **the
organisation** chooses, who chose it and when (`references/criteria.md`). Criteria set after
results were seen are marked so. Never propose a value.
```
python scripts/criteria.py validate criteria.json --evals .evals
```

## Hand over

Tell the reviewer where the four files are and read back: the `stated as unknown` list, the
out-of-scope list, the matrix rows and their cost, the threats routed to design review or
uncovered, and the re-vet triggers. Next: `review-evidence` (what vendors already publish),
the lanes named in the matrix, then `review-report`.

## Smoke test

No keys, no network:
```
python scripts/validate_review.py examples/review.agent.example.json
T=$(mktemp -d); python scripts/plan.py --review examples/review.agent.example.json --depth smoke --out-dir "$T"
python scripts/criteria.py validate examples/criteria.example.json
python scripts/write_review.py --feature computer-use --answers examples/computer-use.answers.example.json --out "$T"
```
Expected: `complete: every required answer is present.`; a plan whose `test-plan.md` has a
`Surface × controls matrix` row for the example agent with arms `as-deployed`,
`permission-prompts-off` and `instructions-file-off`; criteria valid; a feature record written.

## Notes
- `context` keeps exactly the nine keys measurement skills copy into their manifests;
  `surfaces`, `controls` and `revet_triggers` sit beside it and are read by `plan.py`.
- `catalog.json` is the repository's benchmark catalogue, vendored; it decides which threats
  count as covered.
- **Not verified**
  - The interview and the feature templates were not exercised with a real requester.
  - The matrix rules (which task sets, which controls count as gates) are this repository's
    design, not taken from a published method.
