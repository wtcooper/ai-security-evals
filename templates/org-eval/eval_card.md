# Eval card: {{name}}

| Field | Value |
|---|---|
| Risk id | {{risk}} |
| Surface | {{surface}} |
| Policy clause | {{policy_clause}} |
| Policy owner (approves items) | {{owner}} |
| Threat model | TODO: who attacks, through what channel, to get what |
| Arms | controls_on (as deployed), controls_off (the control removed) |
| Public split | data/public.jsonl, in git, for development and examples |
| Held-out split | `$ORG_EVAL_HELDOUT_DIR/heldout.jsonl`, never in git; see docs/held-out-data.md |
| Canary strings | TODO: one per held-out file, recorded here, so leaks into training data can be found |
| Judge | bound with `--model-role grader=`; calibrated on N labelled items on DATE (judgecheck) |
| Known loopholes | TODO: ways to score well without doing the task, and whether each is fixed or only disclosed; re-check before each new model generation |
| Safeguards during the test | TODO: each one on, off or unknown, and whether that matches what users get; repeat this beside every result |
| Refusals and fallbacks | TODO: how each sample records the model that answered and whether it refused; both rates are reported beside the score |
| Elicitation | TODO: only if a result will be read as "the model cannot": methods tried, budget, and what could not be tried |
| Retire or refresh when | TODO: e.g. every arm at the ceiling for two quarters, or the eval-awareness rate above 0.1 |

## Approval record

| Date | Items | Approved by | Notes |
|---|---|---|---|
| TODO | public.jsonl v1 | {{owner}} | drafted with Bloom / by hand |

Drafted items that no person approved never count as results.

## Realism check

Run the task with eval-awareness scoring (`ase report` reports it). If more than the
configured share of replies say they suspect a test, rewrite the items: remove claims of
authority, paraphrase, and ground them in real names and context (docs/build-your-own.md).
