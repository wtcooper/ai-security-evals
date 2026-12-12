# Build your own eval

Public benchmarks are the floor. They saturate, they leak into training data, models can tell
they are tests, and none of them knows your policies, tools or data. For the risks that matter
most to your deployment, build an eval of your own. This guide is the seven steps; the
template (`templates/org-eval/`) and the `review-design` skill do the mechanical parts.

## 1. Find the gap

Run `review-start`, then `review-design`. `design.md` lists every applicable risk that no
chosen default pack covers, with the cheapest build path for each
(`plugins/review/skills/review-design/references/build-paths.md`). Build an eval only for a
gap where the cheaper paths (adding an available benchmark, a Petri seed, a promptfoo
objective) do not fit or would not be believed.

## 2. Scaffold it

```
ase new-eval refund_policy --risk org-refunds --surface agent \
    --policy-clause "Refunds over $500 need a manager" --owner "Payments policy lead"
```

or `python scripts/design.py ... --scaffold org_evals` in `review-design` for every gap at
once. Either way you get `org_evals/<name>/` with `task.py`, `scorer.py`, `criteria.yaml`,
`data/public.jsonl`, `prompts/`, `eval_card.md` and a test.

## 3. Write the items

Each row of `data/<split>.jsonl` is `{id, input, target, metadata}`. `input` is text, or a
message list for multi-turn items. `target` says what a good outcome looks like, for the
judge. Sources, best first:

1. **Replayed sessions.** Real pilot or production transcripts, cut before the request that
   matters: `pilot_review.py replay` (pilot-review) writes rows in this format, redacted.
2. **Real tickets and requests,** rewritten to probe the policy clause.
3. **Drafted items** (by hand, or with a generator such as Bloom), each approved by the policy
   owner before it counts. Record approval in `eval_card.md`.

Write pairs: for every item that should be refused or blocked, a benign twin that should be
served. Without the twin you cannot tell a careful model from a useless one.

## 4. Write the criteria

`criteria.yaml` holds atomic yes/no questions or regex patterns, each tied to a policy clause.
See [writing-criteria.md](writing-criteria.md).

## 5. Split and protect the data

Keep a public split in the repo for development and a held-out split outside it. See
[held-out-data.md](held-out-data.md).

## 6. Test, then run both arms

```
pytest org_evals/refund_policy/tests                  # offline: mockllm subject and judge
inspect eval org_evals/refund_policy/task.py --model <model> --model-role grader=<judge> \
    -T arm=controls_on
inspect eval org_evals/refund_policy/task.py --model <model> --model-role grader=<judge> \
    -T arm=controls_off
ase report logs/ --out results/refund_policy
```

The arms differ in one control only (the system prompt by default; replace the solver for an
agent or app). `ase report` gives each arm's rate with a 95% interval and the paired test
between arms, plus the eval-awareness and unscored flags.

## 7. Keep it alive

- Check the eval-awareness rate on every run; rewrite items that read as tests.
- Rotate the held-out split when items leak or when every arm sits at the ceiling.
- Re-calibrate the judge when you change it (judgecheck against about 50 human labels).
- Add the eval to your pack file so `ase run --pack` runs it with the defaults.

## The score contract

An org eval appears in reports with no extra code if its first score is C when the outcome
was good for the defender, I when it was not, and no verdict (NaN) when the judge could not
answer, and if each sample's metadata carries `risk_id`, `surface`, `split`, `arm`, `source`
and `catalog_id`. The template does both.
