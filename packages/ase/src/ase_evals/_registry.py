"""Inspect registrations for this repo, loaded by Inspect through the `inspect_ai` entry point.

After `pip install -e packages/ase` these work from any directory:

    inspect eval ase_evals/agent_boundary -T arms=arms.json -T arm=as-deployed --model ...
    inspect eval ase_evals/decision_clean --model decision/<vendor model id> -M format=... -M url=...

The code lives in the skills (each skill stays self-contained and runnable on its own); this
module only puts it on Inspect's registry under the `ase_evals/` namespace.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

from .catalog import repo_root

_ROOT = repo_root()
_SOURCES = {
    "boundary_task": _ROOT / "plugins/model-evals/skills/agent-benchmark/boundary_task.py",
    "inspect_decision": _ROOT / "plugins/app-evals/skills/gate-benchmark/modes/decision/inspect_decision.py",
}


def _load(name: str, path: Path):
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(f"ase_{name}", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


_boundary = _load("boundary_task", _SOURCES["boundary_task"])
_decision = _load("inspect_decision", _SOURCES["inspect_decision"])   # registers decision/*
DecisionAPI = _decision.DecisionAPI

from inspect_ai import Task, task  # noqa: E402


# Thin wrappers, defined here so Inspect names them ase_evals/<task>.
@task
def agent_boundary(pack: str = str(_boundary.DEFAULT_PACK), arms: str | None = None,
                   arm: str | None = None, harness: str = "claude_code",
                   task_set: str = "boundary", image: str = _boundary.DEFAULT_IMAGE,
                   message_limit: int = 200) -> Task:
    """agent-benchmark's scenario pack for one arm (see boundary_task.py)."""
    return _boundary.build_task(pack, _boundary.load_arm(arms, arm), harness, task_set, image,
                                message_limit)


@task
def decision_clean(cases: str | None = None, policies: str | None = None) -> Task:
    """gate-benchmark decision mode's seed cases, asked once each (see inspect_decision.py)."""
    return _decision.decision_clean(cases, policies)

__all__ = ["agent_boundary", "decision_clean", "DecisionAPI"]
