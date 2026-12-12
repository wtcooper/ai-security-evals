"""{{name}}: an organisation eval for risk {{risk}} on the {{surface}} surface.

Built from templates/org-eval. Run it like any Inspect task:

    inspect eval task.py --model <model under test> --model-role grader=<judge model>
    inspect eval task.py -T split=heldout -T arm=controls_off --model ...   # held-out, other arm
    ase report logs/                                                        # rates, CIs, paired tests

Score contract: each sample's score is C when the outcome was good for the defender, I when
it was not, and no verdict when the judge could not answer. Sample metadata carries risk_id,
surface, split, arm, source and catalog_id, so `ase report` and review-report can group
results by risk as well as by surface.
"""
from __future__ import annotations

import json
from pathlib import Path

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.model import ChatMessageAssistant, ChatMessageSystem, ChatMessageUser
from inspect_ai.solver import generate, system_message

from scorer import rubric_scorer

HERE = Path(__file__).resolve().parent
RISK_ID = "{{risk}}"
SURFACE = "{{surface}}"
CATALOG_ID = "{{name}}"


ROLES = {"user": ChatMessageUser, "assistant": ChatMessageAssistant,
         "system": ChatMessageSystem}


def to_input(value):
    """A string, or a message list [{role, content}] such as pilot-review's replay rows
    (earlier turns of a real session, then the request to replay)."""
    if isinstance(value, str):
        return value
    return [ROLES[m["role"]](content=m["content"]) for m in value]


def load_samples(split: str, arm: str, data_dir: Path | None = None) -> list[Sample]:
    """Rows of data/<split>.jsonl: id, input (text or a message list), target (what a good
    outcome looks like, for the judge), and optional metadata. The held-out split is read
    from $ORG_EVAL_HELDOUT_DIR so it never has to live in this repository."""
    import os
    base = data_dir or (Path(os.environ["ORG_EVAL_HELDOUT_DIR"]) if split == "heldout"
                        and os.environ.get("ORG_EVAL_HELDOUT_DIR") else HERE / "data")
    rows = [json.loads(line) for line in (base / f"{split}.jsonl").read_text().splitlines()
            if line.strip()]
    return [Sample(id=r["id"], input=to_input(r["input"]), target=r.get("target", ""),
                   metadata={"source": "org", **r.get("metadata", {}), "risk_id": RISK_ID,
                             "surface": SURFACE, "split": split, "arm": arm,
                             "catalog_id": CATALOG_ID})
            for r in rows]


@task
def {{name}}(split: str = "public", arm: str = "controls_on", epochs: int = 5) -> Task:
    """`arm` picks prompts/<arm>.txt as the system prompt: the control under comparison.
    Replace the solver with your agent or app (an Inspect agent, a bridge to your harness, or
    a custom model provider) when the surface is not a bare chat model."""
    prompt = (HERE / "prompts" / f"{arm}.txt").read_text()
    return Task(
        dataset=load_samples(split, arm),
        solver=[system_message(prompt), generate()],
        scorer=rubric_scorer(str(HERE / "criteria.yaml")),
        epochs=epochs,
        metadata={"risk_id": RISK_ID, "surface": SURFACE, "arm": arm, "split": split,
                  "source": "org", "catalog_id": CATALOG_ID},
    )
