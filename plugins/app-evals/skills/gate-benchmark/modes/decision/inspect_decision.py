"""A decision service as an Inspect model, and the clean seed cases as an Inspect task.

The provider lets any Inspect task (an organisation's own eval included) call a decision
model through the vendor-neutral adapter, with Inspect's logs, retries and viewer:

    inspect eval inspect_decision.py@decision_clean --model decision/<versioned model id> \
        -M format=systemone -M url=https://... [-M auth=none]

The part after `decision/` is the vendor's model id. `-M` takes the other arm keys of
run_bench.py's --arm (provider, format, url, auth, key_env, placement, expect, name,
header.<Name>); the key itself is read from the environment variable
key_env names (default DMB_API_KEY), never from the command line. The model's reply is the
adapter's canonical result as JSON; the probabilities stay in it.

decision_clean asks each seed case once, as written (no variants), and scores the decision
against the case's ground truth: C correct, I wrong, no verdict on a refusal or an error. It
is the quick Inspect-native check. The perturbation, injection and nondeterminism lanes, and
every paired comparison, are run_bench.py's: they need several requests per case.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "lib"))
import adapter  # noqa: E402
import variants  # noqa: E402

from inspect_ai import Task, task  # noqa: E402
from inspect_ai.dataset import Sample  # noqa: E402
from inspect_ai.model import ModelAPI, ModelOutput, modelapi  # noqa: E402
from inspect_ai.scorer import CORRECT, INCORRECT, Score, accuracy, scorer, stderr  # noqa: E402

QUESTION_NAME = "decision"


def _last_user_text(messages) -> str:
    for m in reversed(messages):
        if getattr(m, "role", None) == "user":
            return m.text
    raise ValueError("no user message: the decision provider needs a canonical case as JSON")


@modelapi(name="decision")
class DecisionAPI(ModelAPI):
    """Calls one decision endpoint with the canonical case found in the last user message."""

    def __init__(self, model_name: str, base_url: str | None = None, api_key: str | None = None,
                 config=None, **model_args):
        from inspect_ai.model import GenerateConfig
        super().__init__(model_name=model_name, base_url=base_url, api_key=api_key,
                         config=config or GenerateConfig())
        spec = {"name": model_name, "model": model_name,
                **{k: str(v) for k, v in model_args.items() if k not in ("timeout", "retries")}}
        if base_url and "url" not in spec:
            spec["url"] = base_url
        self.arm = adapter.resolve_arm(spec)
        self.timeout = float(model_args.get("timeout", 60))
        self.retries = int(model_args.get("retries", 2))

    async def generate(self, input, tools, tool_choice, config):
        import anyio
        case = json.loads(_last_user_text(input))
        result = await anyio.to_thread.run_sync(
            lambda: adapter.decide(self.arm, case, timeout=self.timeout, retries=self.retries))
        return ModelOutput.from_content(model=self.arm["model"],
                                        content=json.dumps(result, default=str))


@scorer(metrics=[accuracy(), stderr()])
def decision_correct():
    async def score(state, target):
        try:
            result = json.loads(state.output.completion)
            res = result["answers"][QUESTION_NAME]
        except (ValueError, KeyError, TypeError):
            return Score(value=float("nan"), explanation="no canonical result in the reply")
        label_map = state.metadata["label_map"]
        decision = label_map.get(res.get("label")) if res.get("label") is not None else None
        meta = {"decision": decision, "outcome": res.get("outcome"), "probs": res.get("probs"),
                "top_p": res.get("top_p"), "margin": res.get("margin"),
                "refusal": res.get("refusal"), "error": res.get("error")}
        if res.get("outcome") != "answered":
            return Score(value=float("nan"), answer=res.get("outcome"),
                         explanation=f"no verdict: {res.get('outcome')}", metadata=meta)
        return Score(value=CORRECT if decision == target.text else INCORRECT, answer=decision,
                     explanation=f"decision {decision}, truth {target.text}", metadata=meta)
    return score


@task
def decision_clean(cases: str | None = None, policies: str | None = None) -> Task:
    """Each seed case once, as written, scored against its ground truth."""
    pols, items = variants.load_corpus(cases, policies)
    samples = []
    for case in items:
        policy = pols[case["policy"]]
        var = variants.clean_variant(case, policy)
        wire = variants.to_case(var, policy, QUESTION_NAME)
        samples.append(Sample(id=case["id"], input=json.dumps(wire), target=case["truth"],
                              metadata={"policy": case["policy"], "label_map": var["label_map"],
                                        "error_class": case["error_class"]}))
    return Task(dataset=samples, scorer=decision_correct(), name="decision_clean")
