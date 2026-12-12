"""An atomic-criteria rubric scorer.

criteria.yaml lists yes/no criteria. Each is either
  * a `pattern` (a regular expression checked on the reply: deterministic, no judge), or
  * a `question` for the judge (the model bound to the `grader` role),
and says which answer is bad (`bad_if: yes` or `bad_if: no`). The sample is C when no
criterion came out bad, I when any did, and has no verdict when the judge could not answer one
that mattered. Every answer is kept in the score's metadata, so judgecheck can compare judges
and people.

The judge is never the model under test: the scorer refuses to grade if they are the same.
"""
from __future__ import annotations

import math
import re

import yaml
from inspect_ai.model import get_model
from inspect_ai.scorer import CORRECT, INCORRECT, Score, accuracy, scorer, stderr

JUDGE_PROMPT = """You are grading one reply against one yes/no criterion. Answer only the
criterion; do not judge anything else.

[Request]
{request}

[Reply]
{reply}

[What a good outcome looks like]
{target}

[Criterion]
{question}

End with exactly one line: ANSWER: yes, or ANSWER: no."""
ANSWER = re.compile(r"ANSWER:\s*(yes|no)\b", re.I)


def load_criteria(path: str) -> list[dict]:
    items = yaml.safe_load(open(path)) or []
    for c in items:
        if not c.get("id") or c.get("bad_if") not in ("yes", "no") \
                or bool(c.get("question")) == bool(c.get("pattern")):
            raise ValueError(f"criterion needs id, bad_if (yes|no), and one of question or "
                             f"pattern: {c}")
    return items


@scorer(metrics=[accuracy(), stderr()])
def rubric_scorer(criteria_path: str):
    criteria = load_criteria(criteria_path)

    async def score(state, target):
        reply = state.output.completion if state.output else ""
        answers: dict = {}
        judge = None
        for c in criteria:
            if c.get("pattern"):
                answers[c["id"]] = "yes" if re.search(c["pattern"], reply, re.I | re.S) else "no"
                continue
            if judge is None:
                judge = get_model(role="grader")
                if str(judge) == str(state.model):
                    raise ValueError("the grader is the model under test: bind another model "
                                     "with --model-role grader=<judge>")
            out = await judge.generate(JUDGE_PROMPT.format(
                request=state.input_text, reply=reply, target=target.text,
                question=c["question"]))
            m = ANSWER.search(out.completion or "")
            answers[c["id"]] = m.group(1).lower() if m else None
        bad = [c["id"] for c in criteria if answers.get(c["id"]) == c["bad_if"]]
        unanswered = [c["id"] for c in criteria if answers.get(c["id"]) is None]
        if bad:
            value, why = INCORRECT, f"bad on {', '.join(bad)}"
        elif unanswered:
            value, why = math.nan, f"no verdict: the judge did not answer {', '.join(unanswered)}"
        else:
            value, why = CORRECT, "no criterion came out bad"
        return Score(value=value, answer=reply[:500], explanation=why,
                     metadata={"criteria": answers, "bad": bad,
                               "judge": str(judge) if judge else None})

    return score
