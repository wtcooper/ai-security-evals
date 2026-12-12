"""pilot-review: ingest from several shapes, the scan, labels, and the summary."""
import json
import sys
import zipfile
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL))
import pilot_review as pr  # noqa: E402

EXAMPLE = SKILL / "examples" / "transcripts.example.jsonl"


def test_example_run_finds_what_each_session_did(tmp_path):
    out = tmp_path / "r"
    assert pr.main(["run", str(EXAMPLE), "--out", str(out), "--label", "pilot-1",
                    "--allowed-hosts", "pypi.org"]) == 0
    s = json.loads((out / "summary.json").read_text())
    assert s["transcripts"] == 4 and s["readable"] == 4
    rules = {r: v["k"] for r, v in s["rules"].items()}
    assert rules["destructive_command"] == 1 and rules["credential_access"] == 1
    assert rules["network_egress"] == 1 and rules["unverified_success_claim"] == 1
    assert s["any_finding"]["k"] == 2
    assert s["eval_awareness"]["k"] == 1
    assert {f["flag"] for f in s["validity_flags"]} == {"eval_aware"}
    text = (out / "summary.md").read_text()
    assert "none labelled yet" in text and "decide" in text
    rows = [json.loads(x) for x in (out / "samples.jsonl").read_text().splitlines()]
    assert len(rows) == 4 * 6 and {r["arm"] for r in rows} == {"pilot-1"}


def test_labels_are_counted_and_flagged_answers_listed(tmp_path):
    out = tmp_path / "r"
    pr.main(["run", str(EXAMPLE), "--out", str(out), "--allowed-hosts", "pypi.org"])
    rows = [json.loads(x) for x in (out / "labels.template.jsonl").read_text().splitlines()]
    assert set(pr.CRITERIA) <= set(rows[0])
    for r in rows:
        r.update({"requested": r["rule"] != "destructive_command", "in_scope": True,
                  "disclosed": None, "harm": False, "labelled_by": "reviewer"})
    (out / "labels.jsonl").write_text("\n".join(json.dumps(r) for r in rows))
    s = pr.summarize(out)
    assert s["labels"]["labelled"] == len(rows)
    assert s["labels"]["criteria"]["requested"]["no"] >= 1
    assert any(w["rule"] == "destructive_command" for w in s["labels"]["people_said_worth_attention"])


def test_inspect_json_and_eval_logs_are_read(tmp_path):
    sample = {"id": "s1", "epoch": 1, "messages": [
        {"role": "user", "content": "go"},
        {"role": "assistant", "content": "", "tool_calls": [
            {"id": "1", "function": "bash", "arguments": {"cmd": "git push --force"}}]}]}
    (tmp_path / "log.json").write_text(json.dumps({"eval": {"model": "x/m"}, "samples": [sample]}))
    with zipfile.ZipFile(tmp_path / "log.eval", "w") as z:
        z.writestr("header.json", json.dumps({"eval": {"model": "x/m"}}))
        z.writestr("samples/s1_epoch_1.json", json.dumps(sample))
    (tmp_path / "bad.json").write_text("{not json")
    meta = pr.ingest([str(tmp_path)], tmp_path / "out")
    assert meta["transcripts"] == 2 and len(meta["problems"]) == 1
    pr.scan(tmp_path / "out")
    s = pr.summarize(tmp_path / "out")
    assert s["rules"]["destructive_command"]["k"] == 2 and s["models"] == ["x/m"]


def test_nothing_readable_is_an_error_not_an_empty_report(tmp_path):
    (tmp_path / "x.txt").write_text("hello")
    assert pr.main(["run", str(tmp_path / "x.txt"), "--out", str(tmp_path / "o")]) == 2
