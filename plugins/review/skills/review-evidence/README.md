# review-evidence

Collects what is already known about the subject before you measure anything, with a source and a date for each claim.

## What it measures

Nothing itself. It records published claims: system and model cards, benchmark scores, documented limits, data handling, incidents and research. For open weights it also reads the scan results Hugging Face publishes. Something you looked for and did not find is recorded too.

## Kinds of evidence

| Label | Who established the claim |
|---|---|
| `published` | The vendor or a benchmark's authors, in their own document |
| `harvested` | A third party or an automated feed |
| `self_run` | Your organisation, with one of the measurement skills |
| `reviewed` | A person in your organisation who examined it |

## How to run it

Ask your agent, for example: *"Collect the published evidence for the model in review.json."* It follows [`SKILL.md`](SKILL.md): it asks what it needs, shows the size of the run first, then runs and reads the results with you.

By hand:

```
python scripts/evidence.py append --file evidence.jsonl --claim "<what the source says>" \
  --threats <id> --source <url> --provenance published --note "<conditions>"
python scripts/weights_scan.py <org/repo> --out weights.json
python scripts/evidence.py validate evidence.jsonl
python scripts/evidence.py summary evidence.jsonl
```

## Key files

| File | What it is |
|---|---|
| [`SKILL.md`](SKILL.md) | The full instructions the agent follows, including what has not been verified |
| [`references/what-to-harvest.md`](references/what-to-harvest.md) | What to look for, and how to phrase each row |
| [`scripts/evidence.py`](scripts/evidence.py) | Adds, checks and summarises evidence rows |
| [`scripts/weights_scan.py`](scripts/weights_scan.py) | Reads the published scan results for open weights; downloads no weights |
| [`examples/weights.example.json`](examples/weights.example.json) | A sample scan result |

A clean scan means the scanners that ran found nothing. It does not show the weights are free of a backdoor.
