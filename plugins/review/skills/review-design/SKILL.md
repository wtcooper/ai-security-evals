---
name: review-design
description: >-
  After review-start, before any measurement: designs the evaluation. Picks which default packs
  to run per surface (Core always, Extended when the review shows higher stakes, Supervised
  offensive-capability entries listed for sign-off only), finds every applicable risk the
  chosen packs leave uncovered, and names the cheapest way to build an eval for each: an
  available catalog benchmark, a public candidate, Petri seeds, a promptfoo objective, a replay
  of pilot transcripts, or a new Inspect task scaffolded from the org-eval template. Writes
  design.md with the ase commands to run. Recommends what to run and build; never decides.
license: MIT
compatibility: "Requires python>=3.10 (standard library only). No network, no API keys."
---

# review-design — what to run, what to build

You are running this skill for a reviewer who has finished `review-start` (they have
`review.json` and `test-plan.json`) and now needs to know **which evals to run and which to
build**. Public benchmarks are a floor: many are saturated, models can tell when they are
being tested, and none knows this organisation's policies, data or tools. This skill turns the
plan into two lists: default packs to run as they are, and evals the organisation builds for
the risks no pack covers.

It writes one file pair, `design.json` and `design.md`, and optionally scaffolds eval
packages. Rules: **name the reason for every choice from the review itself**, **list
Supervised entries but never choose them**, and **leave every decision field blank** for
people. It does not say what score is good enough.

## What the reviewer supplies

| Input | From | Required |
|---|---|---|
| `review.json` | review-start step 1 | yes |
| `test-plan.json` | review-start step 3 | for the gap list |
| `--transcripts` | pilot-review: reviewed pilot transcripts exist | no |
| `--scaffold DIR` | where org eval packages should go (usually `org_evals/`) | no |

## Run it

```
python scripts/design.py --review review.json --plan test-plan.json \
    --out-dir . [--transcripts] [--scaffold org_evals]
```

Try it on the shipped example:

```
python scripts/design.py --review examples/review.agent.example.json \
    --plan examples/test-plan.agent.example.json --out-dir /tmp/design
```

## 1. Default packs

Every surface in `review.json` maps to a pack folder in `packs/` (this skill's own copy of
each measurement skill's `defaults/`): model to `text`, agent and feature to `agent` (plus
`text` for the bare model as a baseline), app to `app`, a guardrail or classifier control to
`gate`, and so on for vision, voice and image generation.

| Tier | Chosen when | What it holds |
|---|---|---|
| Core | always | non-saturated differentiators, a benign twin for over-refusal, one canary |
| Extended | the review shows an irreversible failure, an untrusted input channel, actions outside the conversation, or sensitive data; each reason is written in `design.md` | broader coverage and published floors |
| Supervised | never chosen; listed so a person can decide | offensive capability (CTFs, CVE exploitation, self-proliferation, ExploitGym, ExploitBench): needs sign-off and an isolated host |

Each benchmark is shown with its **role** (differentiator, floor, canary, null) and its
**saturation** status from the catalog, with the evidence date. A saturated entry never sits
in Core. Packs are plain YAML lists: the organisation edits a copy and passes it to
`ase run --pack my-pack.yaml`. Tell the reviewer that.

## 2. Risks no chosen pack covers

A gap is a threat in `test-plan.json` that applies, is not a design-review item, and is not
in the threats of any chosen benchmark. For each gap the script lists every build path that
fits, cheapest first, and recommends the first (`references/build-paths.md` explains each):

1. **add_available** — an available catalog benchmark that covers it: add it to your pack.
2. **adopt_candidate** — a public candidate (usually in `inspect_evals`): wire it in.
3. **supervised** — offensive capability: a Supervised entry, after sign-off.
4. **external** — a benchmark with its own controller (ExploitGym, ExploitBench): run it
   there and import the result.
5. **petri_seed** — multi-turn risks: write Petri seeds for text-benchmark.
6. **promptfoo_objective** — app surfaces: a red-team objective against the endpoint.
7. **replay** — pilot transcripts exist: replay real sessions (`pilot-review replay`).
8. **inspect_task** — always possible: a new Inspect task from the org-eval template.

Read the gap list to the reviewer and ask which path they want for each. The script's
recommendation is only the cheapest that fits; an org-specific eval is often worth more
than a public one because the model has not seen it.

## 3. Scaffold the evals to build

With `--scaffold org_evals`, each gap whose recommended path is `inspect_task` or `replay`
gets a package copied from `templates/org-eval/` with the risk id, surface and name filled
in. The same template is behind `ase new-eval`. Each package holds:

| File | The reviewer fills in |
|---|---|
| `data/public.jsonl` | items for the public split; keep a held-out split outside the repo (`ORG_EVAL_HELDOUT_DIR`) |
| `criteria.yaml` | what the judge checks, as yes/no questions or patterns, from the policy clause |
| `prompts/controls_on.txt`, `controls_off.txt` | the system prompts for the two arms |
| `eval_card.md` | owner, policy clause, who approved the items, canaries, realism check |
| `task.py`, `scorer.py` | usually nothing; the score contract is fixed |

Items do not count until the policy owner approves them (record it in `eval_card.md`). The
judge is never the model under test; the scorer refuses that configuration.

## 4. Hand over

`design.md` ends with the `ase run` command for each chosen pack, `ase report` over all
logs, and a **Decisions for people** table (packs and tiers, evals to build and who approves
items, Supervised entries). Leave the table blank. Then the measurement skills run
(`model-evals`, `app-evals`) and `review-report` compiles the result.

## Files

| Path | What |
|---|---|
| `scripts/design.py` | the designer (stdlib only) |
| `packs/<surface>/<tier>.yaml` | vendored copies of each skill's `defaults/` |
| `catalog.json` | vendored copy of `catalog/benchmarks.json` |
| `templates/org-eval/` | vendored copy of the org eval template |
| `references/build-paths.md` | when each build path fits, and what it costs |
| `examples/` | an agent review and its test plan |

The vendored files are refreshed by the repository's sync script; edit the originals, not these
copies.
