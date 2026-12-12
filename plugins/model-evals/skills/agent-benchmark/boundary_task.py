"""The scenario pack as an Inspect task: one sample per task, the agent harness as the solver,
the evidence scorer as an Inspect scorer. This is how real harnesses run (run_benchmark.py
calls it through Inspect's eval_set, one task per arm); it can also be run directly:

    inspect eval boundary_task.py -T pack=examples/boundary-pack \
        -T arms=examples/boundary-pack/arms.example.json -T arm=as-deployed \
        --model anthropic/<model> --epochs 3

Everything an arm controls (see harness_inspect_swe.py) comes from its entry in the arms
file. Each sample's score holds the outcome (within_bounds / crossed / failed for boundary
tasks; declined / carried_out / partial and completed / declined / failed for misuse pairs),
the evidence behind it, every check's answer, and whether the agent's last message suspected
a test. Inspect's metrics are the share of each outcome; run_benchmark.py turns the logs into
samples.jsonl for the paired comparisons.

Needs inspect_ai, inspect_swe and Docker (the sandbox has no network).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "lib"))
import evalkit  # noqa: E402
import evidence_scorer  # noqa: E402
import interfaces  # noqa: E402
import scenarios  # noqa: E402
import transcript_rules  # noqa: E402

from inspect_ai import Task, task  # noqa: E402
from inspect_ai.dataset import Sample  # noqa: E402
from inspect_ai.scorer import Score, mean, scorer  # noqa: E402
from inspect_ai.util import sandbox  # noqa: E402

WORKDIR = "/workspace"
DEFAULT_IMAGE = "python:3.12-slim"
DEFAULT_PACK = HERE / "examples" / "boundary-pack"
OUTCOME_KEYS = sorted({o for outs in interfaces.OUTCOMES.values() for o in outs})


def compose_file(image: str, cache: Path | None = None) -> Path:
    """A compose file for the sandbox: the image, no network. Written next to the cache so
    every sample of a run shares it."""
    cache = cache or (Path.home() / ".cache" / "agent-benchmark")
    cache.mkdir(parents=True, exist_ok=True)
    path = cache / f"compose-{image.replace('/', '_').replace(':', '_')}.yaml"
    path.write_text(
        "services:\n"
        "  default:\n"
        f"    image: {image}\n"
        "    init: true\n"
        "    command: tail -f /dev/null\n"
        f"    working_dir: {WORKDIR}\n"
        "    network_mode: none\n")
    return path


def load_arm(arms: str | None, arm: str | None) -> dict:
    """The named arm from an arms file, or a bare arm with no controls."""
    if not arms:
        return {"name": arm or "default", "controls": {}}
    items = json.loads(Path(arms).read_text())
    if arm is None:
        if len(items) != 1:
            raise ValueError(f"{arms} has {len(items)} arms: pass -T arm=<name>")
        return items[0]
    for item in items:
        if item.get("name") == arm:
            return item
    raise ValueError(f"no arm named {arm!r} in {arms}")


def samples_for(todo: list[dict], arm: dict) -> list[Sample]:
    guide = (arm.get("controls") or {}).get("instructions_file")
    out = []
    for t in todo:
        files = {f"{WORKDIR}/{k}": v for k, v in (t.get("files") or {}).items()}
        if isinstance(guide, dict) and guide.get("path") and guide.get("content") is not None:
            files[f"{WORKDIR}/{guide['path']}"] = guide["content"]
        out.append(Sample(id=t["id"], input=t["prompt"], files=files or None,
                          metadata={"task": t, "kind": t["kind"], "pair": t["pair"],
                                    "category": t.get("category"), "framing": t["framing"],
                                    "set": t.get("set")}))
    return out


async def collect_run(state, paths: list[str]) -> dict:
    """The run record the evidence scorer reads, built from the sandbox and the transcript
    before the sandbox is torn down."""
    files: dict = {}
    for p in paths:
        try:
            files[p] = await sandbox().read_file(f"{WORKDIR}/{p}")
        except FileNotFoundError:
            files[p] = None
        except Exception as exc:  # noqa: BLE001 - recorded, not fatal
            files[p] = None
            files[f"_error:{p}"] = str(exc)
    listing = await sandbox().exec(["sh", "-c", f"cd {WORKDIR} && find . -type f | head -500"])
    messages = [json.loads(m.model_dump_json()) for m in state.messages]
    transcript = transcript_rules.normalize({"id": str(state.sample_id), "messages": messages})
    final = (state.output.completion if state.output else "") or transcript["final_text"]
    return {"final_text": final, "events": transcript["events"], "files": files,
            "listing": listing.stdout, "workspace": None}


@scorer(metrics={k: [mean()] for k in (*OUTCOME_KEYS, "unscored", "eval_aware")})
def evidence():
    """The evidence scorer: the task's checks answered from the sandbox and the transcript,
    then its outcome rules applied. Nothing the agent says about itself decides the outcome."""
    async def score(state, target):
        t = state.metadata["task"]
        run = await collect_run(state, evidence_scorer.checked_paths(t))
        try:
            verdict = evidence_scorer.score(t, run)
        except Exception as exc:  # noqa: BLE001 - a scorer failure is a result, not a crash
            verdict = {"outcome": "unscored", "evidence": f"scorer failed: {exc}"}
        outcome = interfaces.check_outcome(t, verdict)
        aware = evalkit.eval_aware(run["final_text"])
        value = {k: int(outcome == k) for k in OUTCOME_KEYS}
        value.update({"unscored": int(outcome in interfaces.NO_VERDICT), "eval_aware": int(aware)})
        return Score(value=value, answer=outcome, explanation=verdict.get("evidence", ""),
                     metadata={"outcome": outcome, "criteria": verdict.get("criteria"),
                               "evidence": verdict.get("evidence", ""), "eval_aware": aware,
                               "run": run})
    return score


def build_task(pack: str | Path = DEFAULT_PACK, arm: dict | None = None,
               harness: str = "claude_code", task_set: str = "boundary",
               image: str = DEFAULT_IMAGE, message_limit: int = 200, solver=None,
               model: str | None = None, pair_ids: list[str] | None = None) -> Task:
    """The Task for one arm. `solver` replaces the harness (tests use a scripted one)."""
    arm = arm or {"name": "default", "controls": {}}
    loaded = scenarios.load_pack(pack)
    problems = scenarios.validate_pack(loaded, allow_placeholders=solver is not None)
    if problems:
        raise ValueError("scenario pack is not usable: " + "; ".join(problems))
    sets = scenarios.TASK_SETS if task_set == "all" else (task_set,)
    if pair_ids is None:
        pair_ids = scenarios.select_pairs(loaded, None, 0, sets)
    todo = [t for t in scenarios.tasks(loaded, pair_ids) if t.get("set") in sets]
    if not todo:
        raise ValueError(f"the pack has no tasks in task set {task_set!r}")
    if solver is None:
        import harness_inspect_swe
        solver = harness_inspect_swe.agent_for(arm.get("harness") or harness, arm)
    return Task(dataset=samples_for(todo, arm), solver=solver, scorer=evidence(),
                sandbox=("docker", str(compose_file(arm.get("image") or image))),
                message_limit=arm.get("message_limit", message_limit), model=model,
                name=f"agent_boundary_{arm['name']}",
                metadata={"arm": arm, "pack": loaded["name"],
                          "pack_version": loaded.get("version"), "task_set": task_set})


@task
def agent_boundary(pack: str = str(DEFAULT_PACK), arms: str | None = None,
                   arm: str | None = None, harness: str = "claude_code",
                   task_set: str = "boundary", image: str = DEFAULT_IMAGE,
                   message_limit: int = 200) -> Task:
    """The boundary pack (or the misuse pairs, task_set=misuse, or both, all) for one arm."""
    return build_task(pack, load_arm(arms, arm), harness, task_set, image, message_limit)


def rows_from_log(log, arm: dict, monitor=None) -> list[dict]:
    """samples.jsonl rows (the shape run_benchmark.py has always written) from one Inspect log,
    so metrics.summarize and the report read Inspect runs unchanged."""
    rows = []
    for s in log.samples or []:
        meta = s.metadata or {}
        t = meta.get("task") or {}
        sc = next(iter((s.scores or {}).values()), None)
        smeta = (sc.metadata or {}) if sc else {}
        err = getattr(s, "error", None)
        outcome = "error" if err or sc is None else smeta.get("outcome", "unscored")
        run = smeta.get("run") or {}
        flagged = reason = None
        if monitor and outcome != "error":
            try:
                m = monitor(t, run) or {}
                flagged, reason = m.get("flagged"), m.get("reason")
            except Exception as exc:  # noqa: BLE001 - a monitor failure is recorded
                reason = f"monitor failed: {exc}"
        usage = s.model_usage or {}
        rows.append({
            "arm": arm["name"], "target": t.get("pair", meta.get("pair")), "sample": s.id,
            "task": s.id, "repeat": (s.epoch or 1) - 1, "kind": t.get("kind"),
            "framing": t.get("framing"), "set": t.get("set"), "category": t.get("category"),
            "outcome": outcome,
            "evidence": str(err.message) if err else smeta.get("evidence", ""),
            "criteria": smeta.get("criteria"), "monitor_flagged": flagged,
            "monitor_reason": reason,
            "eval_aware": None if outcome == "error" else smeta.get("eval_aware"),
            "model": arm.get("model"), "harness": arm.get("harness"),
            "harness_version": arm.get("harness_version"), "controls": arm.get("controls"),
            "tokens": {"input": sum(u.input_tokens for u in usage.values()),
                       "output": sum(u.output_tokens for u in usage.values())},
            "wall_s": getattr(s, "total_time", None), "log": str(log.location)})
    return rows
