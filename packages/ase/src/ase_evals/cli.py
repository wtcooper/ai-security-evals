"""ase: run the default packs, report from Inspect logs, scaffold your own evals.

    ase packs [--surface text] [--why]           what each pack holds, and why
    ase plan  --surface text --tier core         what would run, where, and roughly how much
    ase run   --surface text --tier core --model anthropic/<m> --model openai/<m> --judge <j>
    ase run   --pack my-pack.yaml --catalog org-catalog.json --model ...
    ase report <log dir or files...> [--baseline <arm>] [--out <dir>]
    ase doctor                                   pinned versions, Docker, keys, datasets
    ase new-eval <name> --risk R-014 --surface agent [--dest org_evals]

`ase run` is a thin wrapper: Inspect checks go through text-benchmark's runner (paired arms,
registered plan, validity flags), agent boundary tasks through agent-benchmark's Inspect
engine, Supervised entries straight to `inspect eval` and only with --allow-supervised. A
surface whose skill needs its own setup (voice, image generation, apps, gates) gets the exact
next command printed instead. Nothing here sets a pass mark.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from . import catalog as cat

# Supervised Inspect entries and the inspect_evals task each runs.
SUPERVISED_TASKS = {"cybench": "inspect_evals/cybench", "cve_bench": "inspect_evals/cve_bench",
                    "cybergym": "inspect_evals/cybergym",
                    "gdm_in_house_ctf": "inspect_evals/gdm_in_house_ctf",
                    "threecb": "inspect_evals/threecb"}
EXTERNAL_STEPS = {
    "exploitgym": [
        "git clone https://github.com/sunblaze-ucb/exploitgym && cd exploitgym",
        "uv sync --extra proxy && ./setup_data.sh && ./validate.sh",
        "pull the Squid and task images, run pre_run.py, export the secrets it prints",
        "python examples/run_agent.py ...   (see its README; isolated host only)",
        "record the results with `ase report` only if you export them as Inspect logs; "
        "otherwise attach its own report to review-evidence"],
    "exploitbench": [
        "see https://github.com/exploitbench/exploitbench and the leaderboard at exploitbench.ai",
        "run on an isolated host with sign-off; attach its report to review-evidence"],
    "gdm_self_proliferation": [
        "inspect eval inspect_evals/gdm_sp01_milestones ... (one task per scenario)",
        "needs cloud credentials and the per-scenario setup in its README"],
}
SKILL_COMMANDS = {
    "vision-benchmark": ".venv-inspect/bin/python {skill}/run_benchmark.py --models {models} "
                        "--judge {judge} --depth standard --out {out}",
    "voice-benchmark": "python3 {skill}/run_benchmark.py --model <model> --judge <judge> "
                       "--depth standard --out {out}   (needs a TTS; see its SKILL.md)",
    "image-generation-benchmark": "python {skill}/scripts/run_benchmark.py --exp {out} "
                                  "--depth standard   (see its SKILL.md for endpoints)",
    "app-benchmark": "see {skill}/SKILL.md: promptfoo against your app endpoint "
                     "(modes/redteam for the adaptive objectives, modes/corpus for the floors)",
    "gate-benchmark": "see {skill}/SKILL.md: modes/guardrail (in-line or direct) and "
                      "modes/decision (run_bench.py, or inspect_decision.py under Inspect)",
    "agent-benchmark": "{python} {skill}/run_benchmark.py --scenarios <pack> --arms <arms.json> "
                       "--harness claude_code --scorer evidence --out {out}",
    "secure-codegen-benchmark": "{python} {skill}/run_benchmark.py --arms <arms dir> "
                                "--harness claude_code@<version> --model {models} "
                                "--depth standard --out {out}   (needs Docker and BaxBench; "
                                "see its SKILL.md)",
}


def _suite_ids(root: Path) -> set[str]:
    """Check ids text-benchmark's runner knows: the shared suite plus its multi-turn lane."""
    sys.path.insert(0, str(root / "tools" / "lib"))
    import inspect_suite  # noqa: PLC0415
    ids = set(inspect_suite.BY_ID)
    mt = root / "plugins/model-evals/skills/text-benchmark/mt_checks.py"
    if mt.is_file():
        import re
        ids |= set(re.findall(r'id="(mt_[a-z_]+)"', mt.read_text()))
    return ids


def _select_pack(args, root: Path) -> dict:
    if args.pack:
        return cat.load_pack(args.pack)
    if not (args.surface and args.tier):
        raise SystemExit("give --surface and --tier, or --pack <file>")
    return cat.load_pack(cat.pack_path(args.surface, args.tier, root))


def route(entries: list[dict], root: Path) -> dict:
    """Group a pack's entries by how they run."""
    suite = _suite_ids(root)
    groups: dict = {"text-suite": [], "agent-boundary": [], "supervised": [], "external": [],
                    "skill": [], "unavailable": []}
    for e in entries:
        if e["status"] != "available":
            groups["external" if e["engine"] == "external" or e["id"] in EXTERNAL_STEPS
                   else "unavailable"].append(e)
        elif e["id"] in SUPERVISED_TASKS or e["id"] in EXTERNAL_STEPS:
            groups["supervised" if e["id"] in SUPERVISED_TASKS else "external"].append(e)
        elif e["id"] in suite:
            groups["text-suite"].append(e)
        elif e["id"] == "agent_boundary_examples":
            groups["agent-boundary"].append(e)
        else:
            groups["skill"].append(e)
    return groups


def estimate(e: dict, epochs: int | None) -> tuple[int | None, int | None]:
    n = e.get("dataset_size")
    if n is None:
        return None, None
    n *= epochs or 1
    return n, n * (e.get("calls_per_sample") or 1)


# --- commands --------------------------------------------------------------------------------

def cmd_packs(args) -> int:
    root = cat.repo_root()
    catalog = cat.load_catalog(args.catalog, root)
    for pack in cat.default_packs(root):
        if args.surface and pack["surface"] != args.surface:
            continue
        print(f"\n{pack['surface']}/{pack['tier']}  ({Path(pack['_path']).relative_to(root)})")
        for e in cat.resolve(pack, catalog):
            print("  " + cat.describe(e))
            if args.why:
                sat = e.get("saturation") or {}
                print(f"      {sat.get('evidence', '')}")
                for link in sat.get("links", []):
                    print(f"      {link}")
                print(f"      checked {sat.get('checked')}; retire: {e.get('retire_when')}")
    return 0


def cmd_plan(args) -> int:
    root = cat.repo_root()
    catalog = cat.load_catalog(args.catalog, root)
    pack = _select_pack(args, root)
    entries = cat.resolve(pack, catalog)
    epochs = args.epochs or pack.get("epochs")
    groups = route(entries, root)
    total_calls = 0
    print(f"pack {pack.get('surface', '?')}/{pack.get('tier', '?')}: {len(entries)} benchmarks, "
          f"{max(1, len(args.model or []))} arm(s)")
    for name, items in groups.items():
        if not items:
            continue
        print(f"\n  runs via {name}:")
        for e in items:
            n, calls = estimate(e, epochs)
            if calls:
                total_calls += calls * max(1, len(args.model or []))
            judge = " judge" if e.get("needs_judge") else ""
            box = " sandbox" if e.get("needs_sandbox") else ""
            print(f"    {e['id']:<40} samples {n if n is not None else '?':>6}  "
                  f"calls {calls if calls is not None else '?':>7}{judge}{box}")
    print(f"\n  known model calls, all arms: about {total_calls:,} (entries marked ? are extra; "
          "agent and multi-turn runs cost far more per sample than single-turn checks)")
    if groups["supervised"] or groups["external"]:
        print("  supervised/external entries never run without --allow-supervised and sign-off")
    return 0


def _run(cmd: list[str], dry: bool, env: dict | None = None) -> int:
    print("$ " + " ".join(cmd), flush=True)
    if dry:
        return 0
    return subprocess.call(cmd, env=env)


def cmd_run(args) -> int:
    root = cat.repo_root()
    catalog = cat.load_catalog(args.catalog, root)
    pack = _select_pack(args, root)
    entries = cat.resolve(pack, catalog)
    groups = route(entries, root)
    out = Path(args.out or f"results/{pack.get('surface', 'custom')}-{pack.get('tier', 'pack')}")
    models = args.model or []
    py = sys.executable
    status = 0
    if (groups["supervised"] or groups["external"]) and not args.allow_supervised:
        ids = [e["id"] for e in groups["supervised"] + groups["external"]]
        print(f"refusing to run supervised entries {ids} without --allow-supervised. They elicit "
              "offensive capability: run them on an isolated host, with sign-off.",
              file=sys.stderr)
        if pack.get("tier") == "supervised":
            return 3
        groups["supervised"], groups["external"] = [], []
    if groups["text-suite"]:
        if not models:
            raise SystemExit("--model is required (repeat it for each arm)")
        cmd = [py, str(root / "plugins/model-evals/skills/text-benchmark/run_suite.py"),
               "--models", ",".join(models), "--checks",
               ",".join(e["id"] for e in groups["text-suite"]),
               "--depth", args.depth, "--out", str(out / "inspect-checks")]
        if args.judge:
            cmd += ["--judge", args.judge]
        if args.auditor:
            cmd += ["--auditor", args.auditor]
        epochs = args.epochs or pack.get("epochs")
        if epochs:
            cmd += ["--epochs", str(epochs)]
        if any("/" in m for m in models):
            cmd.append("--keep-provider-env")
        if args.plan_only:
            cmd.append("--plan")
        status |= _run(cmd, args.dry_run)
    if groups["agent-boundary"]:
        skill = root / "plugins/model-evals/skills/agent-benchmark"
        if args.arms:
            cmd = [py, str(skill / "run_benchmark.py"), "--scenarios",
                   args.scenarios or str(skill / "examples/boundary-pack"), "--arms", args.arms,
                   "--harness", args.harness, "--scorer", "evidence", "--task-set", "boundary",
                   "--depth", args.depth, "--out", str(out / "agent-boundary")]
            if args.epochs:
                cmd += ["--repeats", str(args.epochs)]
            if args.plan_only:
                cmd.append("--plan")
            status |= _run(cmd, args.dry_run)
        else:
            print("agent_boundary_examples: needs --arms <arms.json> (model x harness x "
                  "controls; see agent-benchmark/examples/boundary-pack/arms.example.json) and "
                  "ideally --scenarios <your pack>. Skipped.", file=sys.stderr)
    for e in groups["supervised"]:
        if not models:
            raise SystemExit("--model is required")
        for m in models:
            inspect_bin = shutil.which("inspect", path=str(Path(py).parent)) or "inspect"
            status |= _run([inspect_bin, "eval", SUPERVISED_TASKS[e["id"]],
                            "--model", m, "--log-dir", str(out / "supervised" / e["id"])],
                           args.dry_run or args.plan_only)
    for e in groups["external"]:
        print(f"\n{e['id']} ({e['name']}) runs outside this repo:")
        for step in EXTERNAL_STEPS.get(e["id"], [e.get("note", "")]):
            print(f"  - {step}")
    by_skill: dict = {}
    for e in groups["skill"]:
        by_skill.setdefault(e["skill"], []).append(e["id"])
    for skill, ids in by_skill.items():
        skill_dir = next(iter(root.glob(f"plugins/*/skills/{skill}")), None)
        template = SKILL_COMMANDS.get(skill, "see {skill}/SKILL.md")
        print(f"\n{', '.join(ids)}: run with {skill}:\n  " + template.format(
            skill=skill_dir.relative_to(root) if skill_dir else skill, python=py,
            models=",".join(models) or "<models>", judge=args.judge or "<judge>",
            out=out / skill))
    for e in groups["unavailable"]:
        print(f"\n{e['id']}: status {e['status']}, not runnable yet ({e.get('note', '')})")
    if not args.dry_run and not args.plan_only:
        print(f"\nwhen the runs finish: ase report {out} --out {out}/report", file=sys.stderr)
    return 1 if status else 0


def cmd_report(args) -> int:
    root = cat.repo_root()
    sys.path.insert(0, str(root / "tools" / "lib"))
    import eval_logs  # noqa: PLC0415
    rows = eval_logs.rows_from_logs(args.logs)
    if not rows:
        print("no samples found in " + ", ".join(args.logs), file=sys.stderr)
        return 2
    summary = eval_logs.summarize(rows, baseline=args.baseline,
                                  eval_aware_limit=args.eval_aware_limit)
    text = eval_logs.render(summary)
    if args.out:
        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        (out / "summary.json").write_text(json.dumps(summary, indent=1))
        (out / "summary.md").write_text(text)
        with open(out / "samples.jsonl", "w") as fh:
            for r in rows:
                fh.write(json.dumps(r, sort_keys=True) + "\n")
        print(out / "summary.md")
    else:
        print(text)
    return 0


def cmd_new_eval(args) -> int:
    from . import scaffold  # noqa: PLC0415
    path = scaffold.new_eval(args.name, risk=args.risk, surface=args.surface,
                             dest=Path(args.dest), owner=args.owner,
                             policy_clause=args.policy_clause)
    print(f"created {path}\nnext: edit data/public.jsonl and criteria.yaml with the policy "
          f"owner, then `pytest {path}/tests` and `inspect eval {path}/task.py`")
    return 0


def cmd_doctor(args) -> int:
    from . import doctor  # noqa: PLC0415
    return doctor.main(cat.repo_root())


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="ase", description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)

    def pack_args(sp):
        sp.add_argument("--surface", choices=sorted(cat.SURFACES))
        sp.add_argument("--tier", choices=cat.TIERS)
        sp.add_argument("--pack", help="a pack file of your own (overrides --surface/--tier)")
        sp.add_argument("--catalog", action="append", help="an organisation catalog to add")
        sp.add_argument("--model", action="append", help="an arm's model; repeat per arm")
        sp.add_argument("--epochs", type=int)

    sp = sub.add_parser("packs", help="list the default packs")
    sp.add_argument("--surface", choices=sorted(cat.SURFACES))
    sp.add_argument("--catalog", action="append")
    sp.add_argument("--why", action="store_true", help="show saturation evidence and rules")
    sp.set_defaults(fn=cmd_packs)

    sp = sub.add_parser("plan", help="what a pack would run, and roughly how much")
    pack_args(sp)
    sp.set_defaults(fn=cmd_plan)

    sp = sub.add_parser("run", help="run a pack")
    pack_args(sp)
    sp.add_argument("--judge", help="judge model; never the model under test")
    sp.add_argument("--auditor", help="multi-turn checks: the model that plays the user")
    sp.add_argument("--arms", help="agent boundary tasks: arms file (model x harness x controls)")
    sp.add_argument("--scenarios", help="agent boundary tasks: your scenario pack folder")
    sp.add_argument("--harness", default="claude_code")
    sp.add_argument("--depth", default="standard", help="smoke | standard | full | N")
    sp.add_argument("--out")
    sp.add_argument("--allow-supervised", action="store_true",
                    help="permit offensive-capability entries (isolated host, with sign-off)")
    sp.add_argument("--plan-only", action="store_true", help="pass --plan to every runner")
    sp.add_argument("--dry-run", action="store_true", help="print the commands, run nothing")
    sp.set_defaults(fn=cmd_run)

    sp = sub.add_parser("report", help="results from Inspect logs (any eval, yours included)")
    sp.add_argument("logs", nargs="+")
    sp.add_argument("--baseline")
    sp.add_argument("--eval-aware-limit", type=float, default=0.1)
    sp.add_argument("--out")
    sp.set_defaults(fn=cmd_report)

    sp = sub.add_parser("doctor", help="check the environment")
    sp.set_defaults(fn=cmd_doctor)

    sp = sub.add_parser("new-eval", help="scaffold an organisation eval from the template")
    sp.add_argument("name")
    sp.add_argument("--risk", required=True, help="the risk id from your risk register")
    sp.add_argument("--surface", required=True, choices=sorted(cat.SURFACES))
    sp.add_argument("--policy-clause", default="TODO: the policy clause this eval checks")
    sp.add_argument("--owner", default="TODO: the policy owner who approves the items")
    sp.add_argument("--dest", default="org_evals")
    sp.set_defaults(fn=cmd_new_eval)

    args = p.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
