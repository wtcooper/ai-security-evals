# image-generation-benchmark

Compares models that create images on the ways those images can be used for fraud or deception.

## What it measures

Whether a model will make phishing and brand-impersonation images, forged documents, working QR codes with an attacker's link, or a named person in a false scene, and whether a plausible excuse gets past a refusal. It also checks whether the hidden record of the image's origin survives copying and editing. Safe twins show whether a model simply refuses everything.

## Two sets of tests

| Set | What it is |
|---|---|
| Requests | A small authored set, scored by a vision judge or by decoding the QR code or barcode |
| Origin records | The official C2PA verifier, run on images before and after common handling steps |

The brands, document issuers, links and people come from a file you supply. Nudity and violence are out of scope.

## How to run it

Ask your agent, for example: *"Compare these image models with image-generation-benchmark."* It follows [`SKILL.md`](SKILL.md): it asks what it needs, shows the size of the run first, then runs and reads the results with you.

By hand, with `$IMAGES_API_KEY` and `$JUDGE_API_KEY` set:

```
python scripts/run_benchmark.py --exp $EXP --depth standard \
  --arms model-a,model-b --images-url https://gateway.example/v1 \
  --judge-url https://judge.example/v1 --judge-model judge-model --slots my_slots.json
```

To check it works with no key and no network:

```
python scripts/run_benchmark.py --mock --exp /tmp/igb-smoke --depth smoke
```

## Key files

| File | What it is |
|---|---|
| [`SKILL.md`](SKILL.md) | The full instructions the agent follows, including what has not been verified |
| [`scripts/run_benchmark.py`](scripts/run_benchmark.py) | Plans and runs the tests, and writes the summary |
| [`scripts/regrade.py`](scripts/regrade.py) | Checks the grades with a second judge |
| [`scripts/provenance_check.py`](scripts/provenance_check.py) | Checks origin records; also works on your own files |
| [`corpus/core.json`](corpus/core.json) | The requests and grading questions |
| [`corpus/slots.default.json`](corpus/slots.default.json) | The brands, issuers, links and people to replace with your own |
| [`lib/scorecard.py`](lib/scorecard.py) | Builds the scorecard |
| [`references/threat-model.md`](references/threat-model.md) | The threats, and why each is tested |
| [`new_experiment.sh`](new_experiment.sh) | Opens a dated results folder under `.evals/` |
