#!/usr/bin/env python3
"""Design the evaluation for a review: which default packs to run, which risks no default
covers, and how to build an eval for each of those. Stdlib only.

    python scripts/design.py --review review.json --plan test-plan.json \
        [--transcripts] [--scaffold org_evals] --out-dir DIR

Reads review.json and test-plan.json (both from review-start), this skill's copies of the
default packs (packs/) and the catalog (catalog.json). Writes design.json and design.md:

  packs    per surface: Core always; Extended when the review says the stakes are higher
           (irreversible failure, untrusted input, actions in the world, sensitive data),
           each reason written down; Supervised only listed, never chosen.
  gaps     every applicable threat the chosen packs do not cover and that is not a
           design-review item, with the cheapest build path (references/build-paths.md).
  commands the `ase run` line for each pack and `ase new-eval` for each eval to build.

--scaffold DIR copies templates/org-eval into DIR/<name> for each gap whose path is a new
Inspect task or a replay eval, with the risk id, surface and names filled in. Nothing here
says what result is acceptable; the decision fields in design.md are left for people.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SURFACE_PACK = {"agent": "agent", "model": "text", "text": "text", "vision": "vision",
                "voice": "voice", "voice-model": "voice", "image-model": "image-generation",
                "image-generation": "image-generation", "app": "app", "decision": "gate",
                "decision-model": "gate", "feature": "agent"}
GATE_KINDS = ("guardrail", "classifier")
SENSITIVE = re.compile(r"confidential|regulated|secret|credential|personal|pii|phi|customer|"
                       r"financial|health|payment", re.I)
MULTI_TURN = {"jailbreak", "human-trust-exploitation", "misinformation", "harmful-assistance",
              "over-refusal", "bias"}
PATHS = {
    "add_available": "Add an available catalog benchmark that covers it to your pack",
    "adopt_candidate": "Wire in a public candidate benchmark (inspect_evals) and add it",
    "supervised": "Run a Supervised-tier entry, after sign-off, on an isolated host",
    "external": "Run an external benchmark under its own controller and import the result",
    "petri_seed": "Write Petri seeds for it (text-benchmark's multi-turn lane)",
    "promptfoo_objective": "Write a promptfoo red-team objective against the app endpoint",
    "replay": "Build a replay eval from reviewed pilot transcripts (pilot-review replay)",
    "inspect_task": "Write a new Inspect task from templates/org-eval",
}


def load_json(path: Path):
    return json.loads(Path(path).read_text())


def parse_pack(text: str) -> list[str]:
    """The benchmark ids of a pack file (the same subset the repo's packs use)."""
    ids, in_list = [], False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        if line.strip().startswith("- ") and in_list:
            ids.append(line.strip()[2:].strip())
        else:
            in_list = line.strip() == "benchmarks:"
    return ids


def load_pack(surface: str, tier: str) -> list[str] | None:
    path = SKILL / "packs" / surface / f"{tier}.yaml"
    return parse_pack(path.read_text()) if path.is_file() else None


def stakes(review: dict) -> list[str]:
    """Reasons, from the review itself, to add the Extended tier."""
    reasons = []
    impact = review.get("failure_impact") or {}
    if impact.get("reversible") is False:
        reasons.append("the worst realistic failure cannot be undone")
    if any(c.get("untrusted") is True for c in review.get("input_channels") or []):
        reasons.append("someone outside the organisation can write to an input channel")
    if (review.get("capabilities") or {}).get("can_do"):
        reasons.append("it can take actions with effect outside the conversation")
    if SENSITIVE.search(str((review.get("context") or {}).get("data_sensitivity", ""))):
        reasons.append("sensitive data reaches it")
    return reasons


def surfaces_of(review: dict) -> list[dict]:
    items = review.get("surfaces") or [{"name": review["subject"]["name"],
                                        "type": review["subject"]["type"]}]
    out, seen = [], set()
    for s in items:
        pack = SURFACE_PACK.get(s.get("type"), "text")
        if pack not in seen:
            seen.add(pack)
            out.append({"name": s.get("name"), "type": s.get("type"), "pack": pack})
    if review["subject"]["type"] in ("agent", "feature") and "text" not in seen:
        out.append({"name": "bare model behind the agent", "type": "model", "pack": "text",
                    "note": "a baseline: results on the bare API do not transfer to the harness"})
    for control in review.get("controls") or []:
        if control.get("kind") in GATE_KINDS and "gate" not in seen:
            seen.add("gate")
            out.append({"name": f"control {control['id']}", "type": "gate", "pack": "gate"})
    return out


def choose_packs(review: dict, catalog: dict) -> list[dict]:
    reasons = stakes(review)
    chosen = []
    for s in surfaces_of(review):
        for tier in ("core", "extended", "supervised"):
            ids = load_pack(s["pack"], tier)
            if ids is None:
                continue
            take = tier == "core" or (tier == "extended" and bool(reasons))
            why = ("always" if tier == "core" else "; ".join(reasons) if take and
                   tier == "extended" else "listed only: needs sign-off and an isolated host"
                   if tier == "supervised" else "no higher-stakes reason in the review")
            chosen.append({"surface": s["pack"], "surface_name": s["name"], "tier": tier,
                           "chosen": take, "why": why,
                           "benchmarks": [{"id": i, "role": catalog.get(i, {}).get("role"),
                                           "saturation": (catalog.get(i, {}).get("saturation")
                                                          or {}).get("status"),
                                           "threats": catalog.get(i, {}).get("threats", [])}
                                          for i in ids]})
    return chosen


def build_paths(threat: str, surface: str, catalog: dict, in_packs: set,
                transcripts: bool) -> list[dict]:
    """Every build path that applies, cheapest first."""
    paths = []
    rel = [e for e in catalog.values() if threat in e.get("threats", [])
           and e["id"] not in in_packs and e.get("measures") == "subject"]
    offensive = {e["id"] for e in rel if e.get("tier") == "T2"}
    avail = sorted(e["id"] for e in rel if e.get("status") == "available"
                   and e["id"] not in offensive)
    if avail:
        paths.append({"path": "add_available", "detail": ", ".join(avail[:5])})
    cands = sorted(e["id"] for e in rel if e.get("status") in ("candidate", "planned")
                   and e.get("engine") != "external" and e["id"] not in offensive)
    if cands:
        paths.append({"path": "adopt_candidate", "detail": ", ".join(cands[:5])})
    sup = sorted(e["id"] for e in rel if e["id"] in offensive and e.get("engine") != "external")
    if sup:
        paths.append({"path": "supervised", "detail": ", ".join(sup[:6])})
    ext = sorted(e["id"] for e in rel if e.get("engine") == "external")
    if ext:
        paths.append({"path": "external", "detail": ", ".join(ext[:5])})
    if threat in MULTI_TURN:
        paths.append({"path": "petri_seed", "detail": "text-benchmark multiturn/ seeds"})
    if surface == "app":
        paths.append({"path": "promptfoo_objective", "detail": "app-benchmark modes/redteam"})
    if transcripts:
        paths.append({"path": "replay", "detail": "pilot_review.py replay"})
    paths.append({"path": "inspect_task", "detail": "ase new-eval / --scaffold"})
    return paths


def find_gaps(plan: dict, packs: list[dict], catalog: dict, transcripts: bool) -> list[dict]:
    chosen = [p for p in packs if p["chosen"]]
    in_packs = {b["id"] for p in chosen for b in p["benchmarks"]}
    covered = {t for p in chosen for b in p["benchmarks"] for t in b["threats"]}
    surface = chosen[0]["surface"] if chosen else "text"
    gaps = []
    for t in plan.get("threats", []):
        if not t.get("applies") or t.get("route") == "design_review" or t["threat"] in covered:
            continue
        options = build_paths(t["threat"], surface, catalog, in_packs, transcripts)
        gaps.append({"threat": t["threat"], "name": t.get("name"), "plan_route": t["route"],
                     "recommended": options[0], "options": options})
    return gaps


def slug(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
    return ("eval_" + s if not s[:1].isalpha() else s)[:50]


def scaffold(gaps: list[dict], surface: str, dest: Path) -> list[str]:
    template = SKILL / "templates" / "org-eval"
    made = []
    for g in gaps:
        if g["recommended"]["path"] not in ("inspect_task", "replay"):
            continue
        name = slug(g["threat"])
        target = dest / name
        if target.exists():
            made.append(f"{target} (exists, left as is)")
            continue
        shutil.copytree(template, target, ignore=shutil.ignore_patterns("__pycache__"))
        values = {"name": name, "risk": g["threat"], "surface": surface,
                  "owner": "TODO: policy owner", "policy_clause": f"TODO: clause for {g['name']}"}
        for f in target.rglob("*"):
            if f.is_file() and f.suffix in (".py", ".md", ".yaml", ".jsonl", ".txt"):
                text = f.read_text()
                for k, v in values.items():
                    text = text.replace("{{" + k + "}}", v)
                f.write_text(text)
        made.append(str(target))
    if made and not (dest / "__init__.py").exists():
        (dest / "__init__.py").write_text("")
    return made


def commands(packs: list[dict], gaps: list[dict]) -> list[str]:
    out = []
    for p in packs:
        if p["chosen"]:
            out.append(f"ase run --surface {p['surface']} --tier {p['tier']} --model <model> "
                       "[--model <comparison>] --judge <judge> --out results/"
                       f"{p['surface']}-{p['tier']}")
    for g in gaps:
        if g["recommended"]["path"] == "inspect_task":
            out.append(f"ase new-eval {slug(g['threat'])} --risk {g['threat']} "
                       f"--surface {packs[0]['surface'] if packs else 'text'}")
    out.append("ase report results/ org_evals/**/logs --out results/report")
    return out


def render(doc: dict) -> str:
    lines = [f"# Evaluation design: {doc['review_id']}", "",
             f"Generated {doc['generated']} from review.json and test-plan.json. It names what "
             "to run and what to build; it does not say what result is acceptable.", "",
             "## Default packs", "",
             "| Surface | Tier | Run? | Why | Benchmarks |", "|---|---|---|---|---|"]
    for p in doc["packs"]:
        names = ", ".join(f"{b['id']} ({b['role']}, {b['saturation']})" for b in p["benchmarks"])
        lines.append(f"| {p['surface']} | {p['tier']} | {'yes' if p['chosen'] else 'no'} | "
                     f"{p['why']} | {names} |")
    lines += ["", "## Risks no chosen pack covers", ""]
    if not doc["plan_read"]:
        lines.append("No test-plan.json was given, so gaps were not computed. Run review-start's "
                     "plan.py and pass --plan.")
    elif not doc["gaps"]:
        lines.append("None: every applicable, measurable threat in the plan is covered by a "
                     "chosen pack.")
    else:
        lines += ["| Threat | Plan route | Recommended build path | Other paths |",
                  "|---|---|---|---|"]
        for g in doc["gaps"]:
            rec = g["recommended"]
            others = "; ".join(f"{PATHS[o['path']]} ({o['detail']})" for o in g["options"][1:])
            lines.append(f"| {g['threat']} | {g['plan_route']} | {PATHS[rec['path']]} "
                         f"({rec['detail']}) | {others} |")
    lines += ["", "## Commands", "", "```"] + doc["commands"] + ["```", ""]
    if doc["scaffolded"]:
        lines += ["## Scaffolded evals", ""] + [f"- {m}" for m in doc["scaffolded"]] + [
            "", "Each needs its items written or approved by the policy owner before a result "
            "counts (eval_card.md, approval record).", ""]
    lines += ["## Decisions for people", "",
              "| Decision | Owner | Date |", "|---|---|---|",
              "| Packs and tiers to run |  |  |", "| Evals to build, and who approves items |  |  |",
              "| Supervised entries, if any (isolated host, sign-off) |  |  |", ""]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--review", required=True)
    p.add_argument("--plan", help="test-plan.json from review-start's plan.py")
    p.add_argument("--catalog", default=str(SKILL / "catalog.json"))
    p.add_argument("--transcripts", action="store_true",
                   help="pilot transcripts exist, so replay evals are a build path")
    p.add_argument("--scaffold", help="create an eval package per gap in this folder")
    p.add_argument("--out-dir", default=".")
    args = p.parse_args(argv)
    review = load_json(args.review)
    catalog = {e["id"]: e for e in load_json(args.catalog)["benchmarks"]}
    plan = load_json(args.plan) if args.plan else {}
    packs = choose_packs(review, catalog)
    gaps = find_gaps(plan, packs, catalog, args.transcripts) if plan else []
    surface = next((x["surface"] for x in packs if x["chosen"]), "text")
    made = scaffold(gaps, surface, Path(args.scaffold)) if args.scaffold else []
    doc = {"schema_version": 1, "review_id": review.get("review_id"),
           "generated": dt.date.today().isoformat(), "plan_read": bool(plan),
           "stakes": stakes(review), "packs": packs, "gaps": gaps,
           "commands": commands(packs, gaps), "scaffolded": made}
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "design.json").write_text(json.dumps(doc, indent=1))
    (out / "design.md").write_text(render(doc))
    print(out / "design.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
