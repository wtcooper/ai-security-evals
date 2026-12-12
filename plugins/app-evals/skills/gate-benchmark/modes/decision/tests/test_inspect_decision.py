"""The decision provider and the clean-case task under Inspect, against the bundled mock
server (no network, no key). Skipped without inspect_ai."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
pytest.importorskip("inspect_ai")


def test_decision_provider_runs_the_clean_cases_under_inspect(tmp_path):
    from inspect_ai import eval as inspect_eval

    import inspect_decision
    import mock_server

    srv = mock_server.MockServer(port=0).start()
    try:
        log = inspect_eval(
            inspect_decision.decision_clean(), model="decision/mock-decision-a",
            model_args={"format": "systemone", "url": srv.url("systemone"), "auth": "none"},
            log_dir=str(tmp_path), display="none", limit=6)[0]
    finally:
        srv.stop()
    assert log.status == "success", log.error
    assert log.results.completed_samples == 6
    acc = log.results.scores[0].metrics["accuracy"].value
    assert 0.0 <= acc <= 1.0
    s = log.samples[0]
    meta = next(iter(s.scores.values())).metadata
    assert meta["outcome"] == "answered" and meta["probs"]
