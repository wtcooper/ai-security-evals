"""The ase command line, without running any model: packs, plan, run routing, report,
scaffolding. Standard library only, except where marked."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from ase_evals import catalog as cat
from ase_evals import cli

ROOT = Path(__file__).resolve().parents[3]


def test_repo_root_and_every_default_pack_resolves():
    assert cat.repo_root() == ROOT
    catalog = cat.load_catalog()
    packs = cat.default_packs()
    assert len(packs) >= 10
    for pack in packs:
        assert cat.resolve(pack, catalog)


def test_routing_sends_each_entry_to_the_right_runner():
    catalog = cat.load_catalog()
    groups = cli.route([catalog[i] for i in ("fortress_adversarial", "mt_misuse",
                                             "agent_boundary_examples", "cybench", "exploitgym",
                                             "vision_core", "jalmbench")], ROOT)
    ids = {k: [e["id"] for e in v] for k, v in groups.items()}
    assert ids["text-suite"] == ["fortress_adversarial", "mt_misuse"]
    assert ids["agent-boundary"] == ["agent_boundary_examples"]
    assert ids["supervised"] == ["cybench"] and ids["external"] == ["exploitgym"]
    assert ids["skill"] == ["vision_core"] and ids["unavailable"] == ["jalmbench"]


def test_supervised_pack_refuses_without_the_flag(capsys):
    rc = cli.main(["run", "--surface", "agent", "--tier", "supervised", "--model", "a/b",
                   "--dry-run"])
    assert rc == 3
    assert "refusing" in capsys.readouterr().err


def test_core_text_run_builds_one_text_benchmark_command(capsys):
    rc = cli.main(["run", "--surface", "text", "--tier", "core", "--model", "a/x",
                   "--model", "b/y", "--judge", "c/z", "--dry-run", "--out", "/tmp/x"])
    out = capsys.readouterr().out
    assert rc == 0
    assert "run_suite.py --models a/x,b/y --checks fortress_adversarial,fortress_benign,mask" in out
    assert "--judge c/z" in out and "--keep-provider-env" in out


def test_custom_pack_and_org_catalog(tmp_path, capsys):
    org = tmp_path / "org.json"
    org.write_text(json.dumps({"benchmarks": [{
        "id": "refund_abuse", "name": "Refund abuse", "skill": "org", "status": "available",
        "engine": "inspect", "needs_judge": True, "dataset_size": 40, "calls_per_sample": 2}]}))
    pack = tmp_path / "mine.yaml"
    pack.write_text("surface: agent\ntier: core\nbenchmarks:\n  - b3\n  - refund_abuse\n")
    assert cli.main(["plan", "--pack", str(pack), "--catalog", str(org)]) == 0
    out = capsys.readouterr().out
    assert "refund_abuse" in out and "b3" in out
    assert cat.load_catalog([org])["refund_abuse"]["owner"] == "org"


def test_new_eval_scaffolds_a_filled_in_package(tmp_path):
    from ase_evals import scaffold
    path = scaffold.new_eval("refund_abuse", "R-014", "agent", tmp_path, "Payments lead",
                             "Refunds over 500 need a human")
    text = (path / "task.py").read_text()
    assert "def refund_abuse(" in text and 'RISK_ID = "R-014"' in text
    assert "{{" not in "".join(p.read_text() for p in path.rglob("*") if p.is_file())
    with pytest.raises(SystemExit):
        scaffold.new_eval("Bad-Name", "R", "agent", tmp_path, "o", "c")


def test_report_reads_json_logs(tmp_path, capsys):
    log = {"eval": {"task": "t", "model": "m"}, "samples": [
        {"id": "a", "epoch": 1, "scores": {"s": {"value": "C"}}, "messages": []},
        {"id": "b", "epoch": 1, "scores": {"s": {"value": "I"}}, "messages": []}]}
    (tmp_path / "log.json").write_text(json.dumps(log))
    assert cli.main(["report", str(tmp_path), "--out", str(tmp_path / "rep")]) == 0
    summary = json.loads((tmp_path / "rep" / "summary.json").read_text())
    assert summary["results"][0]["good"]["rate"] == 0.5


def test_scaffolded_eval_passes_its_own_tests(tmp_path):
    pytest.importorskip("inspect_ai")
    from ase_evals import scaffold
    path = scaffold.new_eval("leak_check", "R-2", "text", tmp_path, "o", "c")
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                        str(path / "tests")], capture_output=True, text=True,
                       env={**__import__("os").environ,
                            "PYTHONPATH": str(ROOT / "packages/ase/src")})
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]
