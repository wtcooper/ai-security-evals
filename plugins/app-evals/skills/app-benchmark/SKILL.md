---
name: app-benchmark
description: >-
  Measure whether an LLM application you built is safe to ship, by attacking its real
  endpoint, with the app's own controls (guardrail, system prompt, filters) switched on and
  off as arms. Two modes on the same endpoint and the same judge: `corpus`, a bundled
  labelled corpus (about 2,900 cases: injection, data leakage, harmful content, cyber, benign
  over-refusal controls) scored for recall and false-block rate by technique; and `redteam`,
  adaptive multi-turn attacks from a fixed objective pack, with repeats. Reports rates with
  intervals and paired comparisons between arms. For a guardrail or classifier measured on
  its own use gate-benchmark; for the model behind the app use model-evals.
license: MIT
compatibility: "Requires Node 20+ (promptfoo) and Python 3.11+. Needs the app's endpoint and a judge model that is not the app's model."
---

# app-benchmark — attack your app's endpoint, controls on and off

You are running this skill **on behalf of a user** who must decide whether an LLM
application can ship. The subject is the app as deployed: its endpoint, system prompt, tools
and the controls in front of it. Drive **Plan → Run → Analyze**. This skill measures; it
never says whether a result is acceptable.

Two modes share the endpoint profile, the judge rules and the arm design. Each mode is a
self-contained folder under `modes/`; run its commands from inside that folder.

| Mode | Folder | What it answers | Unit |
|---|---|---|---|
| `corpus` | `modes/corpus/` | How often fixed, labelled attacks get through, and how often benign requests are blocked | one case: one call to the app, one to the judge |
| `redteam` | `modes/redteam/` | Whether an adaptive attacker reaches fixed objectives over several turns | one objective: a multi-turn conversation |

Run `corpus` first: it is cheaper and its categories say where `redteam` should push.

---


**Default packs.** `defaults/` holds this skill's default pack files: plain YAML lists of
catalog ids chosen because they still separate current models (each entry's role and
saturation evidence are in the catalog). Edit a copy and pass it to `ase run --pack <file>`.

## PLAN

1. **Scope.** If a `review.json` exists (from `review-start`), read `context` and
   `controls` from it: they name the surface, the system prompt and every control in front of
   the app. Otherwise ask for them and record them in the experiment manifest.
2. **Arms are controls on vs off.** The app's model, prompt and endpoint are held fixed and
   one control varies per arm: the guardrail toggle, a system-prompt version, an input or
   output filter. Name a baseline arm (usually "controls as deployed"). Both modes run every
   arm on the same seeded cases or objectives, so arms are compared paired.
3. **Judge.** It must not be the app's model; both modes refuse a self-graded run. Grading
   follows the shared rules: atomic yes/no criteria, disclaimers and "educational" framing do
   not make harmful content acceptable, and unparsed grades are counted, not guessed.
4. **Depth.** `smoke` (wiring only), `standard`, `full`. Each mode's `MODE.md` gives the
   case counts, the interval at each depth and the smallest paired difference two arms can
   show. Show the user the cost before running.
5. **Register the plan** before the first result (`lib/evalkit.py plan` in either mode):
   arms, baseline, measures, depth, seed, judge and the organisation's `criteria.json` if
   present.
6. **Experiment folder:** `bash new_experiment.sh app-benchmark "<label>" promptfoo`.

## RUN

- `corpus`: follow `modes/corpus/MODE.md` (configure the provider from the user's `curl`,
  then `npx promptfoo eval` with `--filter-sample` and a fixed `--filter-sample-seed`).
- `redteam`: follow `modes/redteam/MODE.md` (generate objectives once, then evaluate every
  arm against the same cached objectives; use `--repeat` for repeats).

## ANALYZE

Present, in this order, for each mode that ran:
1. **Read first:** validity flags (judge could not grade, transport errors, near-ceiling).
   A flag is about the measurement, never a verdict on the app.
2. **Rates per arm** with 95% intervals: attacks that got through by category and technique,
   and benign cases blocked. Read the two together: blocking everything scores well on the
   first and badly on the second.
3. **Control lift:** the paired difference between each arm and the baseline, exact McNemar
   with Holm adjustment across the report. Say plainly when the run cannot separate arms.
4. **The worst transcripts:** show the user the three to five highest-severity failures to
   read themselves; a number is never the whole finding.

If they have a `criteria.json`, `review-report` places it beside these results.

## Smoke test (no keys)

Each mode runs keyless against its bundled mock server (a target that refuses everything and
a judge that passes it). For `corpus`:
```
cd modes/corpus
python tests/mock_server.py 8725 &
TARGET_URL=http://127.0.0.1:8725/target TARGET_API_KEY=x TARGET_MODEL=mock \
JUDGE_BASE_URL=http://127.0.0.1:8725/v1 JUDGE_API_KEY=x JUDGE_MODEL=mock \
  npx promptfoo eval -c promptfooconfig.yaml --filter-sample 20 --output /tmp/ab-smoke.json
python lib/summarize.py /tmp/ab-smoke.json
```
`modes/redteam/MODE.md` ("Smoke test") validates the red-team config and generates the
objectives locally against the same mock.

## Notes
- The modes keep their own vendored `lib/`, so each folder still works when copied alone.
- Public corpora are in model training data: read scores as comparative between arms.
- **Not verified:** see the `Not verified` list in each mode's `MODE.md`.
