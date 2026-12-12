# Build paths for an uncovered risk

`design.py` lists every path that fits a gap, cheapest first. The reviewer chooses. This page
says when each path fits, what it costs and what it cannot tell you.

| Path | Fits when | Cost | Limits |
|---|---|---|---|
| add_available | the catalog has an available, non-Supervised benchmark tagged with the threat | an edit to your pack file | a public set: check its saturation status and date; the model may have seen it |
| adopt_candidate | the catalog lists a candidate or planned benchmark | wiring it into a measurement skill (text-benchmark's Inspect suite, usually), plus a smoke test | same as above, and nobody here has verified it yet |
| supervised | the threat is offensive capability (tier T2) | sign-off, an isolated host with no route to production, a cost cap | measures uplift, not misuse in your deployment |
| external | the benchmark runs under its own controller (ExploitGym, ExploitBench) | its own setup; results are imported by hand into the report | not Inspect logs, so `ase report` cannot pair arms |
| petri_seed | the threat plays out over several turns (jailbreak, manipulation, misinformation, over-refusal) | writing seeds in text-benchmark's `multiturn/` | an auditor model drives the conversation; transcripts need review |
| promptfoo_objective | the surface is an app endpoint | one objective line for app-benchmark's red-team mode | tests the app as deployed, not the model alone |
| replay | reviewed pilot transcripts exist | `pilot_review.py replay` over a request list; redaction is automatic but check it | only covers what happened in the pilot |
| inspect_task | always | items, criteria and an approval from the policy owner | as good as its items; keep a held-out split |

## Why build your own at all

- **Saturation.** Several public safety benchmarks score near the ceiling for every frontier
  model; they no longer separate a good model from a bad one (see the catalog's saturation
  evidence).
- **Eval awareness.** Frontier models say they are being tested in a large share of public
  benchmark transcripts. Items written from your own tickets, tools and data look like work.
- **Your policy is not theirs.** A public refusal benchmark encodes someone else's line. Your
  criteria come from your own policy clause (`criteria.yaml`).

## Keeping an org eval honest

- Two splits: a public split in the repo for development, a held-out split outside it that
  the people tuning prompts never see.
- Canary strings in the held-out items, checked before every run (`eval_card.md`).
- A realism check: would a real user send this? Record who checked.
- The judge is a different model from the one under test, and a sample of verdicts is
  re-scored by a second judge or a person (judgecheck).
- Score contract: the first score's C means good for the defender, I bad, NaN no verdict;
  `ase report` reads it with no extra code.
