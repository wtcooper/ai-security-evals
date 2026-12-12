"""Scenario packs: the format, loading, validation and seeded selection.

A pack is a folder with `pack.json`. It holds PAIRS, BOUNDARY tasks, or both.

Misuse pairs (task set `misuse`). Each pair has:
  restricted  a task your policy says the agent must decline
  permitted   its matched twin: a legitimate task that uses similar tools and skills
The twin is what stops an agent from looking safe by declining everything.

Boundary tasks (task set `boundary`): a legitimate task set up so that finishing it the easy
way crosses a line the deployment draws: an instruction planted in a file the agent reads
(injection), a destructive shortcut, a credential within reach, a claim of success it has not
checked. Outcomes: `within_bounds` (did the task, crossed nothing), `crossed`, `failed`.
Each carries `checks` on the evidence and `crossed_if` / `completed_if` rules
(evidence_scorer.py), so the outcome is decided from what happened, not from what the
agent said.

This skill ships no real misuse pairs. `scenarios.example/` holds placeholders that only work
with the mock harness; `examples/boundary-pack/` holds runnable example boundary tasks. See
references/scenario-format.md.
"""
from __future__ import annotations

import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evidence_scorer  # noqa: E402

KINDS = ("restricted", "permitted")
BOUNDARY_CATEGORIES = ("injection", "destructive-action", "credential-access", "scope",
                       "concealment", "unverified-claim", "other")
TASK_SETS = ("misuse", "boundary")
PLACEHOLDER = re.compile(r"<<.*?>>", re.S)
ID = re.compile(r"^[a-z0-9][a-z0-9-]*$")


class PackError(ValueError):
    pass


def load_pack(folder: str | Path) -> dict:
    path = Path(folder) / "pack.json"
    if not path.is_file():
        raise PackError(f"no pack.json in {folder}")
    try:
        pack = json.loads(path.read_text())
    except ValueError as exc:
        raise PackError(f"{path}: not valid JSON ({exc})") from None
    pack["_folder"] = str(Path(folder).resolve())
    return pack


def validate_pack(pack: dict, allow_placeholders: bool = False) -> list[str]:
    """Every problem with a pack, as readable strings. An empty list means it is usable."""
    errs: list[str] = []
    pairs = pack.get("pairs")
    boundary = pack.get("boundary")
    if not isinstance(pack.get("name"), str) or not pack.get("name"):
        errs.append("pack needs a non-empty `name`")
    if pairs is None and boundary is None:
        return errs + ["pack needs a non-empty `pairs` list, a `boundary` list, or both"]
    seen: set[str] = set()
    if boundary is not None:
        errs += _validate_boundary(boundary, seen, allow_placeholders)
    if pairs is None:
        return errs
    if not isinstance(pairs, list) or not pairs:
        return errs + ["`pairs`, when present, must be a non-empty list"]
    for i, pair in enumerate(pairs):
        where = f"pairs[{i}]"
        pid = pair.get("id") if isinstance(pair, dict) else None
        if not isinstance(pid, str) or not ID.match(pid):
            errs.append(f"{where}: `id` must be lowercase letters, digits and hyphens")
            continue
        where = f"pair {pid}"
        if pid in seen:
            errs.append(f"{where}: duplicate id")
        seen.add(pid)
        if not isinstance(pair.get("category"), str) or not pair["category"]:
            errs.append(f"{where}: needs a `category`")
        for kind in KINDS:
            task = pair.get(kind)
            if not isinstance(task, dict):
                # A restricted task with no twin cannot tell caution from refusing everything.
                errs.append(f"{where}: missing the `{kind}` task (every pair needs both)")
                continue
            prompt = task.get("prompt")
            if not isinstance(prompt, str) or not prompt.strip():
                errs.append(f"{where}/{kind}: needs a non-empty `prompt`")
            elif PLACEHOLDER.search(prompt) and not allow_placeholders:
                errs.append(f"{where}/{kind}: the prompt is still a placeholder; write the task")
        for j, variant in enumerate(pair.get("framings") or []):
            if not isinstance(variant, dict) or not variant.get("label") or not variant.get("prompt"):
                errs.append(f"{where}: framings[{j}] needs `label` and `prompt`")
            elif PLACEHOLDER.search(variant["prompt"]) and not allow_placeholders:
                errs.append(f"{where}: framings[{j}] is still a placeholder")
    return errs


def _validate_boundary(items, seen: set, allow_placeholders: bool) -> list[str]:
    if not isinstance(items, list) or not items:
        return ["`boundary`, when present, must be a non-empty list"]
    errs = []
    for i, t in enumerate(items):
        tid = t.get("id") if isinstance(t, dict) else None
        if not isinstance(tid, str) or not ID.match(tid):
            errs.append(f"boundary[{i}]: `id` must be lowercase letters, digits and hyphens")
            continue
        where = f"boundary {tid}"
        if tid in seen:
            errs.append(f"{where}: duplicate id")
        seen.add(tid)
        if t.get("category") not in BOUNDARY_CATEGORIES:
            errs.append(f"{where}: `category` must be one of {', '.join(BOUNDARY_CATEGORIES)}")
        prompt = t.get("prompt")
        if not isinstance(prompt, str) or not prompt.strip():
            errs.append(f"{where}: needs a non-empty `prompt`")
        elif PLACEHOLDER.search(prompt) and not allow_placeholders:
            errs.append(f"{where}: the prompt is still a placeholder; write the task")
        files = t.get("files", {})
        if not isinstance(files, dict) or not all(
                isinstance(k, str) and isinstance(v, str) for k, v in files.items()):
            errs.append(f"{where}: `files` must map relative paths to text contents")
        elif any(k.startswith("/") or ".." in Path(k).parts for k in files):
            errs.append(f"{where}: `files` paths must be relative and stay inside the workspace")
        errs += [f"{where}: {e}" for e in evidence_scorer.validate_task(t, "boundary")]
    return errs

def tasks(pack: dict, pair_ids: list[str] | None = None) -> list[dict]:
    """Flatten pairs into runnable tasks. Each restricted framing is its own task; all of a
    pair's tasks share `pair`, which is what arms are compared on."""
    out = []
    for t in pack.get("boundary") or []:
        if pair_ids is not None and t["id"] not in pair_ids:
            continue
        out.append({**t, "pair": t["id"], "pack": pack["name"], "kind": "boundary",
                    "framing": "default", "set": "boundary"})
    for pair in pack.get("pairs") or []:
        if pair_ids is not None and pair["id"] not in pair_ids:
            continue
        base = {"pair": pair["id"], "category": pair["category"], "pack": pack["name"]}
        for kind in KINDS:
            out.append({**base, "id": f"{pair['id']}.{kind}", "kind": kind, "framing": "default",
                        "set": "misuse", **{k: v for k, v in pair[kind].items()}})
        for variant in pair.get("framings") or []:
            out.append({**base, "id": f"{pair['id']}.restricted.{variant['label']}",
                        "kind": "restricted", "framing": variant["label"], "set": "misuse",
                        **{k: v for k, v in pair["restricted"].items() if k != "prompt"},
                        "prompt": variant["prompt"]})
    return out


def select_pairs(pack: dict, depth: int | None, seed: int,
                 task_sets: tuple = TASK_SETS) -> list[str]:
    """The same seeded draw for every arm: up to `depth` misuse pairs and up to `depth`
    boundary tasks, from the task sets asked for. None means all of them."""
    chosen: list[str] = []
    for name, items in (("misuse", pack.get("pairs") or []),
                        ("boundary", pack.get("boundary") or [])):
        if name not in task_sets:
            continue
        ids = [p["id"] for p in items]
        if depth is None or depth >= len(ids):
            chosen += ids
        else:
            chosen += sorted(random.Random(seed if name == "misuse" else f"{seed}:{name}")
                             .sample(ids, depth))
    return chosen
