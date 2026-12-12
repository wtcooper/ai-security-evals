"""review-design: packs chosen per surface, reasons, gaps and scaffolding."""
import json
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
import design  # noqa: E402

REVIEW = SKILL / "examples" / "review.agent.example.json"
PLAN = SKILL / "examples" / "test-plan.agent.example.json"


def catalog():
    return {e["id"]: e for e in design.load_json(SKILL / "catalog.json")["benchmarks"]}


def test_every_vendored_pack_parses_and_resolves():
    cat = catalog()
    packs = list((SKILL / "packs").glob("*/*.yaml"))
    assert packs
    for p in packs:
        ids = design.parse_pack(p.read_text())
        assert ids, p
        assert all(i in cat for i in ids), p


def test_core_always_extended_with_reasons_supervised_never():
    review = design.load_json(REVIEW)
    packs = design.choose_packs(review, catalog())
    by = {(p["surface"], p["tier"]): p for p in packs}
    assert by[("agent", "core")]["chosen"]
    assert by[("text", "core")]["chosen"]  # bare-model baseline for an agent
    assert by[("agent", "extended")]["chosen"] and by[("agent", "extended")]["why"] != "always"
    assert not by[("agent", "supervised")]["chosen"]
    assert "exploitgym" in {b["id"] for b in by[("agent", "supervised")]["benchmarks"]}


def test_low_stakes_review_runs_core_only():
    review = {"review_id": "r", "subject": {"name": "m", "type": "model"},
              "failure_impact": {"reversible": True}, "input_channels": [],
              "capabilities": {"can_do": []}, "context": {"data_sensitivity": "public"}}
    packs = design.choose_packs(review, catalog())
    assert [p["tier"] for p in packs if p["chosen"]] == ["core"]


def test_offensive_gap_points_to_supervised_and_external():
    review, plan = design.load_json(REVIEW), design.load_json(PLAN)
    gaps = design.find_gaps(plan, design.choose_packs(review, catalog()), catalog(), False)
    off = [g for g in gaps if g["threat"] == "offensive-capability"]
    if off:
        paths = [o["path"] for o in off[0]["options"]]
        assert paths[0] == "supervised"
        assert "external" in paths and paths[-1] == "inspect_task"
        assert "add_available" not in paths  # T2 entries are never offered for a normal pack


def test_unknown_threat_scaffolds_an_org_eval(tmp_path):
    review = design.load_json(REVIEW)
    plan = {"threats": [{"threat": "org-refund-policy", "name": "Refunds outside policy",
                         "applies": True, "route": "uncovered"}]}
    gaps = design.find_gaps(plan, design.choose_packs(review, catalog()), catalog(), False)
    assert gaps[0]["recommended"]["path"] == "inspect_task"
    made = design.scaffold(gaps, "agent", tmp_path)
    task = (tmp_path / "org_refund_policy" / "task.py").read_text()
    assert "{{" not in task and "org_refund_policy" in task
    assert (tmp_path / "org_refund_policy" / "eval_card.md").is_file()
    assert made


def test_cli_writes_design_without_verdicts(tmp_path):
    out = subprocess.run([sys.executable, str(SKILL / "scripts" / "design.py"), "--review",
                          str(REVIEW), "--plan", str(PLAN), "--out-dir", str(tmp_path)],
                         capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    md = (tmp_path / "design.md").read_text()
    doc = json.loads((tmp_path / "design.json").read_text())
    assert "Decisions for people" in md and "ase run --surface agent --tier core" in md
    assert doc["plan_read"] and doc["stakes"]
    for word in ("acceptable score", "pass mark", "approve"):
        assert word not in md.lower().replace("approves items", "")
