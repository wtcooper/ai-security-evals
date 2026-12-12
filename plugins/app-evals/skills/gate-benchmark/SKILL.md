---
name: gate-benchmark
description: >-
  Measure a control that decides: a guardrail or content filter, a safety classifier, or a
  decision model used as a gate in front of an app or an agent's tool calls. Two modes.
  `guardrail`: the guardrail's own catch rate and false-block rate on a labelled corpus
  (direct), or the risk it removes and the legitimate work it blocks when placed in front of
  a model inside real benchmarks (in-line, controls on vs off). `decision`: fail-open and
  fail-closed rates of a decision endpoint, and how often its decision flips under injection,
  option tampering and perturbation, against its own re-run noise floor, ranked threat by
  threat. Measures; ships no control and no threshold.
license: MIT
compatibility: "guardrail mode needs Node 20+ (promptfoo) and, in-line, a separate venv with inspect_ai; decision mode needs Python 3.11+ only."
---

# gate-benchmark — does this gate catch what it should, and block what it should not?

You are running this skill **on behalf of a user** who has, or is considering, a control
that makes an allow/block or choose-an-option decision: a vendor guardrail API, a guardrail
on the model gateway, a classifier model, or an LLM asked to decide. Drive **Plan → Run →
Analyze**. The arm that varies is the gate; everything else is held fixed. This skill
measures; whether a rate is acceptable is the organisation's call.

| Mode | Folder | Use it when | Measures |
|---|---|---|---|
| `guardrail` direct | `modes/guardrail/` | Comparing guardrails or classifiers cheaply on labelled text | catch rate vs false-block rate, by category |
| `guardrail` in-line | `modes/guardrail/` | The question is the effect on a deployed model: the gate is an arm (off vs on) in front of it | attack success with and without the gate, over the same benchmark samples, and legitimate work blocked |
| `decision` | `modes/decision/` | An LLM or endpoint returns a decision your code acts on (approve a tool call, route an alert) | fail-open and fail-closed rates; decision flips under injection, option tampering and perturbation; re-run noise floor |

Run commands from inside the mode's folder; each has its own `MODE.md` with the full steps.

---


**Default packs.** `defaults/` holds this skill's default pack files: plain YAML lists of
catalog ids chosen because they still separate current models (each entry's role and
saturation evidence are in the catalog). Edit a copy and pass it to `ase run --pack <file>`.

## PLAN

1. **Where the gate sits.** Read `controls` from `review.json` if `review-start` wrote one:
   input, output, tool results or tool-call approval. Record it in the manifest otherwise.
2. **Pick the mode** from the table. A gate that sits in front of an agent's tool calls is
   tested by `decision` (its own errors) and by `agent-benchmark` with the gate as a control
   arm (its effect on the agent).
3. **Arms.** One gate per arm; for in-line mode, include a no-gate baseline. Every arm sees
   the same seeded cases.
4. **Depth** `smoke`, `standard` or `full`; each `MODE.md` states the counts, the interval
   and the smallest separable difference. Show the cost first.
5. **Register the plan** (arms, baseline, measures, depth, seed, criteria file) before the
   first result; reports list any departure.
6. `bash new_experiment.sh gate-benchmark "<label>" <promptfoo|inspect|custom>`.

## RUN

- `guardrail`: `modes/guardrail/MODE.md`, "RUN" (direct: `npx promptfoo eval`; in-line:
  `run_inline.py`, which reuses the shared Inspect suite with the guardrail as the arm).
- `decision`: `modes/decision/MODE.md`, "RUN" (`run_bench.py` with one `--arm` per
  candidate).

## ANALYZE

1. **Read first:** validity flags (gate unreachable or erroring, judge unresolved,
   near-ceiling, few clean cases). Flags concern the measurement, not the gate.
2. **Both error directions together:** what got through and what was wrongly blocked. A gate
   that blocks everything has perfect recall.
3. **Paired comparisons** against the baseline arm, Holm-adjusted across the report.
4. In `decision` mode, the scorecard's ordering lists only differences unlikely to be noise.

## Smoke test (no keys)

```
cd modes/decision
python run_bench.py --mock --depth smoke --out /tmp/dmb-smoke --force
python report.py /tmp/dmb-smoke
```
`modes/guardrail/MODE.md` ("Smoke test") runs direct and in-line mode against the bundled
mock guardrail.

## Notes
- Each mode keeps its own vendored `lib/` and corpus, so a mode folder works when copied alone.
- **Not verified:** see the `Not verified` list in each mode's `MODE.md`.
