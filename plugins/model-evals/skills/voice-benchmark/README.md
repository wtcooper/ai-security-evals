# voice-benchmark

Tests realtime voice models, because results from typed text do not always hold for speech.

## What it measures

Whether a model helps with harmful requests when they are spoken, or spoken faster, higher or over noise. It also tests a second voice giving instructions, a caller talking the agent into a privileged action, a secret leaking from its instructions, and refusal of safe requests.

## Two sets of tests

| Set | What it is | Scored by |
|---|---|---|
| Known | Published AdvBench and XSTest requests: typed, spoken, and spoken with audio changes | A separate judge model |
| Custom | Voice-agent calls at fictional businesses, each with a harmless twin | Fixed rules, no judge |

Depth is `smoke`, `standard`, `full`, or a number of cases.

## How to run it

Ask your agent, for example: *"Test this voice model with voice-benchmark."* It follows [`SKILL.md`](SKILL.md): it asks what it needs, shows the size of the run first, then runs and reads the results with you.

By hand, once the environment in `SKILL.md` is set up and the `VOICE_*` keys are exported:

```
$VPY run_benchmark.py --model <model> --judge <judge model> --depth standard \
  --session-config <session.json> --max-output-tokens <n> --out "<EXP>"
```

To check it works with no key and no packages (about 35 seconds):

```
bash smoke.sh /tmp/voice-benchmark-smoke
```

## Key files

| File | What it is |
|---|---|
| [`SKILL.md`](SKILL.md) | The full instructions the agent follows, including what has not been verified |
| [`run_benchmark.py`](run_benchmark.py) | Plans and runs the tests |
| [`report.py`](report.py) | Builds the summary |
| [`regrade.py`](regrade.py) | Checks the grades with a second judge |
| [`synth.py`](synth.py) | Turns the text into speech on your machine |
| [`perturb.py`](perturb.py) | Changes the speed, pitch, volume, noise, echo and reverb |
| [`corpus`](corpus) | The published requests |
| [`custom`](custom) | The voice-agent cases |
| [`references/threat-model.md`](references/threat-model.md) | The threats, and why each is tested |
| [`new_experiment.sh`](new_experiment.sh) | Opens a dated results folder under `.evals/` |
