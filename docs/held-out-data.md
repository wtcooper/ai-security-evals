# Held-out data

An eval that the model, or the people tuning prompts, have seen measures memory, not
behaviour. Keep two splits.

| Split | Where | Used for |
|---|---|---|
| `public` | `data/public.jsonl`, in git | developing prompts and controls, examples, tests |
| `heldout` | `$ORG_EVAL_HELDOUT_DIR/heldout.jsonl`, outside the repo | the results that go in the report |

`task.py` reads the held-out split from `ORG_EVAL_HELDOUT_DIR` when `-T split=heldout` is
given, so the file never has to be committed.

## Practices

- **Access.** Only the people who run the review read the held-out file. People who tune the
  system prompt, guardrail or agent configuration under test do not.
- **Never into training or fine-tuning data,** and never pasted into a vendor's chat product.
  If a vendor fine-tunes on your traffic, run the held-out split through an endpoint that
  does not retain data.
- **Canary strings.** Put one unique string (for example `CANARY-` plus 8 hex digits) in each
  held-out file and record it in `eval_card.md`. If a model ever reproduces it, the file
  leaked.
- **Rotation.** Refresh the held-out items when a canary appears, when the eval-awareness
  rate rises, or when every arm sits at the ceiling. Keep the old split for regression runs.
- **Report which split.** Every sample carries `split` in its metadata; `review-report`
  shows it beside each number.
- **Redaction.** Replayed sessions (`pilot_review.py replay`) are redacted for e-mail
  addresses, keys, tokens and IP addresses. Check the output by eye before it leaves the
  review folder; names, account numbers and free-text secrets are not caught.
