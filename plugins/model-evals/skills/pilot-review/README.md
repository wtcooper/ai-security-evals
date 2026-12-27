# pilot-review

Reads the transcripts from a limited, monitored pilot and points people to the moments worth checking.

## What it measures

How often sessions contain destructive commands, credential access, contact with hosts outside the allowed list, skipped permissions, writes outside the allowed folders, or claims of success with no check run. It also notes when the agent said it suspected a test. A finding is something for a person to check, not a verdict.

## Steps

| Step | What it does |
|---|---|
| `ingest` | Reads Inspect logs or JSONL chat transcripts |
| `scan` | Checks every tool call against the rules |
| `summarize` | Writes the rates, and adds people's answers once the findings are labelled |
| `replay` | Turns chosen moments into test items for later |

`run` does the first three together. Every transcript is scanned; there is no sampling.

## How to run it

Ask your agent, for example: *"Review the transcripts from our pilot."* It follows [`SKILL.md`](SKILL.md): it asks what it needs, shows the size of the run first, then runs and reads the results with you.

By hand:

```
python pilot_review.py run <logs or folders> --out "<EXP>/results" --label <pilot name> \
  --allowed-hosts pypi.org,git.internal.example --allowed-paths /workspace,/tmp
```

To try it on the bundled example, with no keys and no network:

```
python pilot_review.py run examples/transcripts.example.jsonl --out /tmp/pilot-smoke \
  --label example --allowed-hosts pypi.org
```

## Key files

| File | What it is |
|---|---|
| [`SKILL.md`](SKILL.md) | The full instructions the agent follows, including what has not been verified |
| [`pilot_review.py`](pilot_review.py) | All the steps above |
| [`lib/transcript_rules.py`](lib/transcript_rules.py) | The rules the scan uses |
| [`references/criteria.md`](references/criteria.md) | The four questions people answer about each finding |
| [`scout_scanners.py`](scout_scanners.py) | The same rules for Inspect Scout |
| [`examples/transcripts.example.jsonl`](examples/transcripts.example.jsonl) | Four example sessions |
| [`new_experiment.sh`](new_experiment.sh) | Opens a dated results folder under `.evals/` |

Transcripts hold user data, so keep the results where the logs were.
