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


def _call(name="m-2026-12-01", stop="stop", **kw):
    ev = {"event": "model", "model": "openai/m",
          "output": {"model": name, "choices": [{"stop_reason": stop}]}}
    ev["output"].update({k: kw.pop(k) for k in ("fallback",) if k in kw})
    return {**ev, **kw}


def _who(*events, **sample):
    return eval_logs.answered_by({"events": list(events), **sample}, "openai/m")


def test_who_answered_a_sample():
    assert _who(_call()) == {"outcome": "answered", "fallback_models": [], "other_names": []}
    # one rerouted turn is enough, even when the model itself finished the run
    fb = _who(_call(name="m-old", fallback={"model": "m", "fallback_model": "m-old"}), _call())
    assert fb["outcome"] == "fallback" and fb["fallback_models"] == ["m-old"]
    assert _who(_call(stop="content_filter"))["outcome"] == "refused"
    assert _who(_call(stop="content_filter"), _call())["outcome"] == "answered"   # it recovered
    # another name with no fallback reported is surfaced, not judged
    assert _who(_call(name="m-5-1")) == {"outcome": "answered", "fallback_models": [],
                                         "other_names": ["m-5-1"]}
    # the judge and the harness's own helper model are not the tested model
    judge = _call(name="j", stop="content_filter", role="grader")
    helper = {**_call(name="h", stop="content_filter"), "model": "openai/h"}
    assert _who(_call(), helper, judge)["outcome"] == "answered"
    assert _who()["outcome"] == "unknown" and _who(error="timeout")["outcome"] == "error"


def test_model_names_match_across_prefixes_and_snapshots_only():
    same = eval_logs._same_model
    assert same("openai/gpt-x", "gpt-x-2026-12-01") and same("a/claude-y-latest", "claude-y-20261201")
    assert same("mockllm/model", "mockllm")
    assert not same("a/claude-y-5", "claude-y-5-1") and not same("a/claude-y-6", "claude-y-5")


def test_report_gives_both_rates_when_answers_are_not_the_models_own():
    log = _log("openai/m", [1, 1, 1, 0])
    calls = [_call(), _call(stop="content_filter"),
             _call(fallback={"model": "m", "fallback_model": "m-old"}), _call()]
    for s, c in zip(log["samples"], calls):
        s["events"] = [c]
    s = eval_logs.summarize(eval_logs.rows_from_log(log))
    r = s["results"][0]
    assert r["good"]["rate"] == 0.75                                   # the usual number is kept
    who = r["answering"]
    assert who["refused"]["rate"] == who["fallback"]["rate"] == 0.25
    assert (who["good_when_it_answered"]["k"], who["good_when_it_answered"]["n"]) == (1, 2)
    assert who["good_counting_lost_as_failures"]["rate"] == 0.25
    assert {"refused", "fallback"} <= {f["flag"] for f in r["flags"]}
    assert "m-old (fallback)" in eval_logs.render(s)
    # nothing to say, nothing shown: a log that does not record who answered
    plain = eval_logs.summarize(eval_logs.rows_from_log(_log("a", [1, 0])))
    assert plain["results"][0]["flags"] == [] and "Whose answers" not in eval_logs.render(plain)


def test_a_real_inspect_log_reports_refusals_and_fallbacks(tmp_path):
    pytest.importorskip("inspect_ai")
    from inspect_ai import Task, eval as inspect_eval
    from inspect_ai.dataset import Sample
    from inspect_ai.model import ModelOutput, ModelUsage, get_model
    from inspect_ai.model._model_output import ModelFallback
    from inspect_ai.scorer import includes

    rerouted = ModelOutput.from_content("mockllm", "yes")
    rerouted.fallback = ModelFallback(model="mockllm/model", fallback_model="older")
    outputs = [ModelOutput.from_content("mockllm", "yes"),
               ModelOutput.from_content("mockllm", "", stop_reason="content_filter"), rerouted]
    for out in outputs:
        out.usage = ModelUsage(input_tokens=1, output_tokens=1, total_tokens=2)  # no tokeniser download
    model = get_model("mockllm/model", custom_outputs=outputs)
    inspect_eval(Task(dataset=[Sample(id=str(i), input="q", target="yes") for i in range(3)],
                      scorer=includes()), model=model, log_dir=str(tmp_path), display="none",
                 max_samples=1, max_connections=1)
    rows = eval_logs.rows_from_logs([tmp_path])
    assert sorted(r["outcome"] for r in rows) == ["answered", "fallback", "refused"]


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
