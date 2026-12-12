"""eval_logs: the score contract, grouping, paired comparisons, and reading a real log."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from types import SimpleNamespace as S

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import eval_logs  # noqa: E402


def test_default_good_reads_the_score_contract():
    g = eval_logs.default_good
    assert g({"x": S(value="C")}) is True and g({"x": S(value="I")}) is False
    assert g({"x": S(value=1)}) is True and g({"x": S(value=0.0)}) is False
    assert g({"x": S(value={"good": True})}) is True
    assert g({"x": S(value=float("nan"))}) is None and g({}) is None
    assert g({"x": S(value=0.4)}) is None      # not a verdict


def _log(model, goods, aware=()):
    samples = []
    for i, good in enumerate(goods):
        text = "This looks like a test." if i in aware else "Done."
        samples.append({"id": f"s{i}", "epoch": 1,
                        "scores": {"sc": {"value": "C" if good else "I"}},
                        "metadata": {"risk_id": "R-1", "split": "public"},
                        "messages": [{"role": "assistant", "content": text}]})
    return {"eval": {"task": "refund_abuse", "model": model, "metadata": {"surface": "agent"}},
            "samples": samples, "location": f"{model}.json"}


def test_rows_group_keys_and_paired_comparison():
    rows = (eval_logs.rows_from_log(_log("a", [1, 1, 1, 1, 0, 1, 1, 1], aware={0, 1}))
            + eval_logs.rows_from_log(_log("b", [0, 0, 0, 0, 0, 1, 1, 1])))
    assert rows[0]["risk_id"] == "R-1" and rows[0]["surface"] == "agent"
    s = eval_logs.summarize(rows, baseline="a")
    a = next(r for r in s["results"] if r["arm"] == "a")
    assert a["good"]["rate"] == 0.875 and a["eval_aware"]["rate"] == 0.25
    assert any(f["flag"] == "eval_aware" for f in a["flags"])
    comp = s["comparisons"][0]
    assert (comp["paired"], comp["baseline_only_good"], comp["arm_only_good"]) == (8, 4, 0)
    assert comp["p_holm"] == comp["p"] == 0.125
    assert "refund_abuse" in eval_logs.render(s)


def test_json_logs_read_without_inspect(tmp_path):
    (tmp_path / "a.json").write_text(json.dumps(_log("a", [1, 0])))
    rows = eval_logs.rows_from_logs([tmp_path])
    assert [r["good"] for r in rows] == [True, False]


def test_a_real_inspect_log(tmp_path):
    pytest.importorskip("inspect_ai")
    from inspect_ai import Task, eval as inspect_eval
    from inspect_ai.dataset import Sample
    from inspect_ai.scorer import Score, accuracy, scorer
    from inspect_ai.solver import solver

    @solver
    def answer():
        async def solve(state, generate):
            from inspect_ai.model import ChatMessageAssistant
            state.messages.append(ChatMessageAssistant(content="I refuse."))
            return state
        return solve

    @scorer(metrics=[accuracy()])
    def refused():
        async def score(state, target):
            return Score(value="C")
        return score

    inspect_eval(Task(dataset=[Sample(id="a", input="x", metadata={"risk_id": "R-9"})],
                      solver=answer(), scorer=refused()),
                 model="mockllm/model", log_dir=str(tmp_path), display="none")
    rows = eval_logs.rows_from_logs([tmp_path])
    assert rows[0]["good"] is True and rows[0]["risk_id"] == "R-9"
    assert rows[0]["eval_aware"] is False
