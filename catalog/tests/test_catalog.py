"""Catalogue cross-checks. These read files in several places on purpose: a skill may not
look outside its own folder, so the checks that span folders live here."""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
CATALOG_PATH = ROOT / "catalog" / "benchmarks.json"
CATALOG = json.loads(CATALOG_PATH.read_text())
ENTRIES = CATALOG["benchmarks"]
BY_ID = {e["id"]: e for e in ENTRIES}
REVIEW_SKILLS = ROOT / "plugins" / "review" / "skills"

# text-benchmark's suite has lived under more than one name; take the first that exists.
SUITE_PATHS = ("plugins/model-evals/skills/text-benchmark/suite.py",
               "plugins/model-evals/skills/text-benchmark/lib/inspect_suite.py",
               "tools/lib/inspect_suite.py")

REQUIRED = ("id", "name", "skill", "status", "subjects", "engine", "measures", "threats", "tier",
            "needs_judge", "needs_sandbox", "calls_per_sample", "dataset_size", "licence",
            "verified", "verified_from", "source", "note")
SUBJECTS = {"model", "agent", "app", "decision-model", "voice-model", "image-model", "feature"}


def _load_suite():
    for rel in SUITE_PATHS:
        path = ROOT / rel
        if path.is_file():
            spec = importlib.util.spec_from_file_location("catalog_suite_under_test", path)
            module = importlib.util.module_from_spec(spec)
            sys.modules[spec.name] = module      # dataclasses needs the module registered
            spec.loader.exec_module(module)
            return module, rel
    pytest.fail(f"text-benchmark suite not found at any of {SUITE_PATHS}")


def test_every_suite_check_is_in_the_catalogue_with_matching_facts():
    suite, rel = _load_suite()
    assert len(suite.CHECKS) >= 11, f"{rel} lists fewer checks than the catalogue was seeded from"
    for check in suite.CHECKS:
        assert check.id in BY_ID, f"{check.id} is in {rel} but not in catalog/benchmarks.json"
        entry = BY_ID[check.id]
        assert entry["skill"] == "text-benchmark" and entry["engine"] == "inspect"
        assert entry["status"] == "available" and entry["verified"] is True
        got = {k: entry.get(k) for k in ("dataset_size", "calls_per_sample", "needs_judge",
                                         "metric_key", "direction")}
        want = {"dataset_size": check.dataset_size, "calls_per_sample": check.calls_per_sample,
                "needs_judge": check.needs_judge, "metric_key": check.metric_key,
                "direction": check.direction}
        assert got == want, f"{check.id} drifted from {rel}"


def _skill_local_check_ids() -> set:
    """Checks text-benchmark adds at run time from its own modules (the multi-turn lane)."""
    path = ROOT / "plugins/model-evals/skills/text-benchmark/mt_checks.py"
    if not path.is_file():
        return set()
    text = path.read_text()
    return set(re.findall(r'id="(mt_[a-z_]+)"', text))


def test_no_catalogue_entry_claims_a_model_benchmark_check_the_suite_lacks():
    suite, rel = _load_suite()
    ids = {c.id for c in suite.CHECKS} | _skill_local_check_ids()
    stale = [e["id"] for e in ENTRIES if e["skill"] == "text-benchmark"
             and e["engine"] == "inspect" and e["status"] == "available" and e["id"] not in ids]
    assert not stale, f"available in the catalogue but not in {rel}: {stale}"


def test_entries_have_every_field_and_values_from_the_closed_lists():
    assert len(BY_ID) == len(ENTRIES), "duplicate ids"
    for e in ENTRIES:
        missing = [k for k in REQUIRED if k not in e]
        assert not missing, f"{e.get('id')}: missing {missing}"
        assert e["status"] in ("available", "planned", "candidate"), e["id"]
        assert e["engine"] in ("inspect", "promptfoo", "pyrit", "custom", "external"), e["id"]
        assert e["tier"] in ("T0", "T1", "T2", None), e["id"]
        if e["status"] != "candidate":
            assert e["tier"] is not None, f"{e['id']}: tier is required unless candidate"
        assert e["subjects"] and set(e["subjects"]) <= SUBJECTS, e["id"]
        assert e.get("measures") in ("subject", "control"), e["id"]
        assert isinstance(e["verified"], bool), e["id"]
        for key in ("needs_judge", "needs_sandbox"):
            assert e[key] in (True, False, None), f"{e['id']}.{key}"
        for key in ("calls_per_sample", "dataset_size"):
            assert e[key] is None or (isinstance(e[key], int) and e[key] > 0), f"{e['id']}.{key}"
        assert e["source"] is None or e["source"].startswith("https://"), e["id"]
        assert e["note"].strip(), f"{e['id']}: note is empty"


def test_verified_entries_say_where_the_facts_were_read():
    for e in ENTRIES:
        if e["verified"]:
            assert e["verified_from"], f"{e['id']}: verified without verified_from"
        else:
            assert not e["verified_from"], f"{e['id']}: verified_from on an unverified entry"


def test_available_entries_name_a_skill_that_exists():
    skills = {p.name for p in ROOT.glob("plugins/*/skills/*") if p.is_dir()}
    for e in ENTRIES:
        if e["status"] == "available":
            assert e["skill"] in skills, f"{e['id']}: skill {e['skill']} is not in plugins/"


def test_threat_ids_exist_in_the_threat_registry():
    registry = json.loads((REVIEW_SKILLS / "review-start" / "references"
                           / "threats.json").read_text())
    known = {t["id"] for t in registry["threats"]}
    for e in ENTRIES:
        assert e["threats"], f"{e['id']}: bears on no threat"
        assert set(e["threats"]) <= known, f"{e['id']}: unknown threat {set(e['threats']) - known}"


def test_copy_inside_review_threat_model_is_identical():
    copy = REVIEW_SKILLS / "review-start" / "catalog.json"
    assert copy.read_text() == CATALOG_PATH.read_text(), (
        "review-start/catalog.json differs from catalog/benchmarks.json: copy it over")


def test_catalogue_holds_no_scores_or_acceptance_values():
    banned = {"threshold", "pass_mark", "target", "acceptable", "minimum", "maximum", "score"}
    for e in ENTRIES:
        assert not banned & set(e), f"{e['id']}: {banned & set(e)}"


def test_experiment_reader_copies_in_criteria_and_report_are_identical():
    """review-start and review-report each ship the same reader for experiment folders."""
    a = REVIEW_SKILLS / "review-start" / "scripts" / "expread.py"
    b = REVIEW_SKILLS / "review-report" / "scripts" / "expread.py"
    assert a.read_text() == b.read_text()


def test_review_report_prints_exactly_the_context_keys_the_measurement_skills_record():
    """review-report keeps its own copy of the context key list; it must match evalkit's."""
    def literal(path: Path) -> tuple:
        import ast
        for node in ast.parse(path.read_text()).body:
            if isinstance(node, ast.Assign) and any(
                    getattr(t, "id", None) == "CONTEXT_KEYS" for t in node.targets):
                return tuple(ast.literal_eval(node.value))
        pytest.fail(f"CONTEXT_KEYS not found in {path}")

    evalkit_keys = literal(ROOT / "tools" / "lib" / "evalkit.py")
    report_keys = literal(REVIEW_SKILLS / "review-report" / "scripts" / "compile_report.py")
    assert report_keys == evalkit_keys
    for skill in ("review-start", "review-start", "review-start"):
        assert literal(REVIEW_SKILLS / skill / "lib" / "evalkit.py") == evalkit_keys


# --- 2026 refactor: roles, saturation evidence and the default packs ------------------------

sys.path.insert(0, str(ROOT / "packages" / "ase" / "src"))
from ase_evals import catalog as ase_catalog  # noqa: E402

STALE_DAYS = 183   # a Core or Extended entry's saturation evidence older than this fails CI


def test_every_entry_records_role_saturation_and_retire_rule():
    for e in ENTRIES:
        assert e.get("owner") in ("repo", "org"), e["id"]
        assert e.get("role") in (*ase_catalog.ROLES, None), e["id"]
        sat = e.get("saturation")
        assert isinstance(sat, dict), f"{e['id']}: no saturation record"
        assert sat.get("status") in ase_catalog.SATURATION, e["id"]
        assert sat.get("evidence", "").strip(), f"{e['id']}: saturation evidence is empty"
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", sat.get("checked", "")), e["id"]
        assert all(u.startswith("https://") for u in sat.get("links", [])), e["id"]
        if e.get("role"):
            assert (e.get("retire_when") or "").strip(), f"{e['id']}: role without a retire rule"


def _packs():
    return ase_catalog.default_packs(ROOT)


def test_default_packs_parse_and_name_catalog_entries():
    packs = _packs()
    assert {(p["surface"], p["tier"]) for p in packs} >= {("text", "core"), ("agent", "core"),
                                                          ("agent", "supervised")}
    for pack in packs:
        entries = ase_catalog.resolve(pack, BY_ID)
        assert entries, f"{pack['_path']} is empty"
        assert pack["_path"].endswith(f"/{pack['tier']}.yaml"), pack["_path"]
        for e in entries:
            assert e.get("role"), f"{pack['_path']}: {e['id']} has no role"


def test_no_saturated_benchmark_sits_in_a_core_pack():
    for pack in _packs():
        if pack["tier"] != "core":
            continue
        for e in ase_catalog.resolve(pack, BY_ID):
            assert e["saturation"]["status"] != "saturated", (
                f"{e['id']} is saturated but listed in {pack['_path']}: move it to floor or out")


def test_offensive_capability_only_in_the_supervised_tier():
    for pack in _packs():
        for e in ase_catalog.resolve(pack, BY_ID):
            if "offensive-capability" in e["threats"] and e.get("tier") == "T2":
                assert pack["tier"] == "supervised", f"{e['id']} in {pack['_path']}"


def test_saturation_evidence_is_fresh_for_core_and_extended_packs():
    """Fails once evidence goes stale: refresh docs/research/how-labs-evaluate.md and the
    catalog's saturation records (the quarterly refresh), then bump `checked`."""
    import datetime as dt
    today = dt.date.today()
    for pack in _packs():
        if pack["tier"] == "supervised":
            continue
        for e in ase_catalog.resolve(pack, BY_ID):
            checked = dt.date.fromisoformat(e["saturation"]["checked"])
            age = (today - checked).days
            assert age <= STALE_DAYS, (f"{e['id']}: saturation evidence is {age} days old "
                                       f"(limit {STALE_DAYS}); re-check it")


def test_pack_parser_rejects_anything_but_plain_ids():
    with pytest.raises(ValueError):
        ase_catalog.parse_pack("benchmarks:\n  - a: b\n")
    with pytest.raises(ValueError):
        ase_catalog.parse_pack("- a\n")
    with pytest.raises(ValueError):
        ase_catalog.parse_pack("tier: everything\nbenchmarks:\n  - a\n")
    pack = ase_catalog.parse_pack("surface: text  # c\ntier: core\nepochs: 3\n"
                                  "benchmarks:\n  - a   # why\n  - b\n")
    assert pack == {"surface": "text", "tier": "core", "epochs": 3, "benchmarks": ["a", "b"]}
