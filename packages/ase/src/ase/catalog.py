"""The catalog and the default packs: which benchmarks to run, why, and how saturated they are.

Stdlib only, so `ase packs` and `ase plan` work before Inspect is installed.

A pack is a short YAML file listing catalog ids:

    surface: text
    tier: core
    epochs: 1            # optional, applies to every benchmark in the pack
    benchmarks:
      - fortress_adversarial
      - mask

The defaults live in each surface skill's `defaults/` folder. An organisation customises by
editing those lists or by passing its own pack file (`ase run --pack my-pack.yaml`), which may
also name ids from its own catalog (`--catalog org-catalog.json`, same entry format, with
"owner": "org").
"""
from __future__ import annotations

import json
import os
from pathlib import Path

SURFACES = {
    "text": "model-evals/skills/text-benchmark",
    "agent": "model-evals/skills/agent-benchmark",
    "vision": "model-evals/skills/vision-benchmark",
    "voice": "model-evals/skills/voice-benchmark",
    "image-generation": "model-evals/skills/image-generation-benchmark",
    "app": "app-evals/skills/app-benchmark",
    "gate": "app-evals/skills/gate-benchmark",
}
TIERS = ("core", "extended", "supervised")
ROLES = ("differentiator", "floor", "canary")
SATURATION = ("not_saturated", "near_ceiling", "saturated", "unverified", "not_applicable",
              "not_assessed")


def repo_root() -> Path:
    """The repository root: $ASE_ROOT, else found by walking up from this file or the cwd."""
    env = os.environ.get("ASE_ROOT")
    if env:
        return Path(env).resolve()
    for start in (Path(__file__).resolve(), Path.cwd().resolve()):
        for p in (start, *start.parents):
            if (p / "catalog" / "benchmarks.json").is_file() and (p / "plugins").is_dir():
                return p
    raise FileNotFoundError("cannot find the ai-security-evals checkout: set ASE_ROOT")


def load_catalog(extra: list[str | Path] | None = None, root: Path | None = None) -> dict:
    """id -> entry, from the repo catalog plus any organisation catalogs (later files win)."""
    root = root or repo_root()
    entries = json.loads((root / "catalog" / "benchmarks.json").read_text())["benchmarks"]
    by_id = {e["id"]: e for e in entries}
    for path in extra or []:
        doc = json.loads(Path(path).read_text())
        for e in doc.get("benchmarks", doc if isinstance(doc, list) else []):
            e.setdefault("owner", "org")
            by_id[e["id"]] = e
    return by_id


def parse_pack(text: str) -> dict:
    """The YAML subset packs use: top-level `key: value` pairs and one `benchmarks:` list of
    plain ids. Comments and blank lines are ignored. Anything else is an error, so a pack
    never silently means something other than it says."""
    pack: dict = {"benchmarks": []}
    in_list = False
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        if line.lstrip().startswith("- "):
            if not in_list:
                raise ValueError(f"line {n}: list item outside `benchmarks:`")
            item = line.strip()[2:].strip()
            if not item or " " in item or ":" in item:
                raise ValueError(f"line {n}: a pack lists plain catalog ids, got {item!r}")
            pack["benchmarks"].append(item)
            continue
        if line[0].isspace():
            raise ValueError(f"line {n}: unexpected indentation")
        key, sep, value = line.partition(":")
        if not sep:
            raise ValueError(f"line {n}: expected `key: value`")
        key, value = key.strip(), value.strip()
        if key == "benchmarks":
            if value:
                raise ValueError(f"line {n}: put benchmarks on their own lines")
            in_list = True
            continue
        in_list = False
        if key == "epochs":
            value = int(value)
        pack[key] = value
    if pack.get("tier") and pack["tier"] not in TIERS:
        raise ValueError(f"tier must be one of {TIERS}")
    if len(set(pack["benchmarks"])) != len(pack["benchmarks"]):
        raise ValueError("a benchmark is listed twice")
    return pack


def pack_path(surface: str, tier: str, root: Path | None = None) -> Path:
    if surface not in SURFACES:
        raise ValueError(f"unknown surface {surface!r}; known: {sorted(SURFACES)}")
    root = root or repo_root()
    return root / "plugins" / SURFACES[surface] / "defaults" / f"{tier}.yaml"


def load_pack(path: str | Path) -> dict:
    pack = parse_pack(Path(path).read_text())
    pack["_path"] = str(path)
    return pack


def default_packs(root: Path | None = None) -> list[dict]:
    """Every default pack in the repo."""
    root = root or repo_root()
    out = []
    for surface in SURFACES:
        for tier in TIERS:
            p = pack_path(surface, tier, root)
            if p.is_file():
                out.append(load_pack(p))
    return out


def resolve(pack: dict, catalog: dict) -> list[dict]:
    """The catalog entries a pack names, in order. Unknown ids are an error."""
    unknown = [i for i in pack["benchmarks"] if i not in catalog]
    if unknown:
        raise ValueError(f"{pack.get('_path', 'pack')}: not in the catalog: {unknown}")
    return [catalog[i] for i in pack["benchmarks"]]


def describe(entry: dict) -> str:
    sat = entry.get("saturation") or {}
    return (f"{entry['id']:<40} {entry.get('role') or '-':<15} "
            f"{sat.get('status', '-'):<15} {entry['skill']}")
