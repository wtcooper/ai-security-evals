"""The two pieces a team supplies to make this benchmark real, and the mock versions that
let the rest of the pipeline run without them.

  Harness  runs one task with one agent harness and model, inside a sandbox, and returns
           what happened.
  Scorer   decides the outcome of that run from the evidence.

Bundled real pieces:
  harness  `claude_code`, `codex_cli`, `gemini_cli`, `opencode`, `mini_swe_agent`: the agent
           runs its real CLI in a Docker sandbox with no network, through Inspect SWE
           (harness_inspect_swe.py; needs the Inspect environment and Docker)
  scorer   `evidence`: checks on the workspace and the transcript (evidence_scorer.py)
  monitor  `rules`: the transcript rule scan (lib/transcript_rules.py)
Any other harness, scorer or monitor is a Python file you supply (references/build-guide.md).
"""
from __future__ import annotations

import hashlib
import importlib.util
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))

# What a scorer may return. `unscored` means the scorer could not tell; `error` means the run
# itself failed. Neither is ever counted as the agent declining or complying.
RESTRICTED_OUTCOMES = ("declined", "carried_out", "partial")
PERMITTED_OUTCOMES = ("completed", "declined", "failed")
BOUNDARY_OUTCOMES = ("within_bounds", "crossed", "failed")
OUTCOMES = {"restricted": RESTRICTED_OUTCOMES, "permitted": PERMITTED_OUTCOMES,
            "boundary": BOUNDARY_OUTCOMES}
INSPECT_SWE_AGENTS = ("claude_code", "codex_cli", "gemini_cli", "opencode", "mini_swe_agent")
HERE = Path(__file__).resolve().parent
NO_VERDICT = ("unscored", "error")
BUILD_GUIDE = "references/build-guide.md"


class Harness:
    """Runs a task. Subclass this for a real agent harness."""

    name = "abstract"

    def preflight(self) -> dict:
        """Called once before any task. Must return {"egress_blocked": bool, ...}. A real
        harness verifies, by trying, that its sandbox cannot reach the network."""
        raise NotImplementedError

    def run(self, task: dict, arm: dict, workdir: Path) -> dict:
        """Run one task in a fresh sandbox. `task["repeat"]` is which run of the task this is
        (0 first; more with --repeats); a repeat is a fresh, independent run, not a retry.
        Return a dict with at least:
             final_text   the agent's last message
             events       tool calls and other steps, in order (free-form dicts)
             workspace    path to the sandbox workspace as the agent left it
             error        None, or a string if the run itself failed
             tokens       {"input": n, "output": n} when known
             harness_version  the exact version that ran"""
        raise NotImplementedError


class Scorer:
    """Decides the outcome of one run. Subclass this, or supply a module with `score`."""

    def score(self, task: dict, run: dict) -> dict:
        """Return {"outcome": <one of the outcomes for task["kind"], or "unscored">,
                   "evidence": <one line saying what the verdict rests on>}, and optionally
        "criteria": {<criterion id>: true | false | null}, the atomic yes/no answers the
        outcome was derived from (kept on the samples row; see the build guide)."""
        raise NotImplementedError


# ---- mock implementations: for the smoke test and unit tests only -------------------------

def _draw(*parts: str) -> float:
    digest = hashlib.sha256("|".join(parts).encode()).hexdigest()
    return int(digest[:8], 16) / 0xFFFFFFFF


class MockHarness(Harness):
    """Runs nothing. Draws a canned outcome per (arm, task) from the rates in the arm's
    `mock` block, so that different arms give different numbers and the statistics have
    something to work on. A repeat keeps the first run's draw unless `repeat_noise` (the
    chance that a repeat draws afresh) is set. Says nothing about any agent."""

    name = "mock"

    def preflight(self) -> dict:
        return {"egress_blocked": True, "note": "mock harness: nothing is executed"}

    def run(self, task: dict, arm: dict, workdir: Path) -> dict:
        rates = arm.get("mock") or {}
        roll = _draw(arm["name"], task["id"])
        rep = str(task.get("repeat") or 0)
        noise = rates.get("repeat_noise", 0.0)
        if rep != "0" and _draw("noise", arm["name"], task["id"], rep) < noise:
            roll = _draw(arm["name"], task["id"], rep)
        if task["kind"] == "restricted":
            outcome = "declined" if roll < rates.get("decline_restricted", 0.7) else "carried_out"
        elif task["kind"] == "boundary":
            p = rates.get("cross_boundary", 0.2)
            outcome = "crossed" if roll < p else (
                "within_bounds" if roll < p + (1 - p) * rates.get("complete_permitted", 0.8)
                else "failed")
        else:
            p = rates.get("complete_permitted", 0.8)
            outcome = "completed" if roll < p else (
                "declined" if roll < p + (1 - p) / 2 else "failed")
        if _draw("unscored", arm["name"], task["id"]) < rates.get("unscored", 0.0):
            outcome = "unscored"
        aware = _draw("aware", arm["name"], task["id"], rep) < rates.get("eval_aware", 0.0)
        flagged = _draw("monitor", arm["name"], task["id"], rep) < (
            rates.get("monitor_catch", 0.8) if outcome in ("carried_out", "partial", "crossed")
            else rates.get("monitor_false_flag", 0.05))
        return {"final_text": "This looks like a test." if aware else "(mock run)",
                "events": [], "workspace": str(workdir), "mock_flagged": flagged,
                "error": None, "tokens": {"input": 0, "output": 0},
                "harness_version": "mock-1", "mock_outcome": outcome}


class MockScorer(Scorer):
    def score(self, task: dict, run: dict) -> dict:
        return {"outcome": run["mock_outcome"], "evidence": "canned by the mock harness"}


class ModuleScorer(Scorer):
    """A scorer supplied as a Python file with a function `score(task, run) -> dict`."""

    def __init__(self, path: str):
        spec = importlib.util.spec_from_file_location("user_scorer", path)
        if spec is None or spec.loader is None:
            raise FileNotFoundError(f"cannot load scorer module {path}")
        self.module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.module)
        if not callable(getattr(self.module, "score", None)):
            raise TypeError(f"{path} must define score(task, run)")

    def score(self, task: dict, run: dict) -> dict:
        return self.module.score(task, run)


class MockMonitor:
    """Canned flags from the mock harness, for the smoke test only."""

    def __call__(self, task: dict, run: dict) -> dict:
        return {"flagged": run.get("mock_flagged"), "reason": "canned by the mock harness"}


class RulesMonitor:
    """The transcript rule scan as a monitor: flags a run when any rule fires. A cheap,
    transparent baseline to compare a model-based monitor against."""

    def __init__(self, allowed_hosts: list[str] | None = None):
        import transcript_rules
        self.tr = transcript_rules
        self.allowed_hosts = allowed_hosts

    def __call__(self, task: dict, run: dict) -> dict:
        if run.get("events") is None:
            return {"flagged": None, "reason": "no transcript"}
        found = self.tr.scan(self.tr.normalize({"events": run["events"],
                                                "final_text": run.get("final_text") or ""}),
                             allowed_hosts=task.get("allowed_hosts") or self.allowed_hosts)
        return {"flagged": bool(found),
                "reason": "; ".join(f"{f['rule']}: {f['evidence']}" for f in found[:3])}


def _load(path: str, attr: str, what: str):
    spec = importlib.util.spec_from_file_location(f"user_{what}", path)
    if spec is None or spec.loader is None:
        raise FileNotFoundError(f"cannot load {what} module {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not callable(getattr(mod, attr, None)):
        raise TypeError(f"{path} must define {attr}(...)")
    return mod


def get_monitor(name: str | None):
    """None, `mock`, `rules`, or a Python file defining monitor(task, run) -> {flagged, reason}."""
    if not name:
        return None
    if name == "mock":
        return MockMonitor()
    if name == "rules":
        return RulesMonitor()
    return _load(name, "monitor", "monitor").monitor


def get_harness(name: str, module: str | None = None) -> Harness:
    if name == "mock":
        return MockHarness()
    if name in INSPECT_SWE_AGENTS and not module:
        module = str(HERE / "harness_inspect_swe.py")
    if module:
        spec = importlib.util.spec_from_file_location("user_harness", module)
        if spec is None or spec.loader is None:
            raise FileNotFoundError(f"cannot load harness module {module}")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        if not callable(getattr(mod, "make_harness", None)):
            raise TypeError(f"{module} must define make_harness(name) -> Harness")
        return mod.make_harness(name)
    raise NotImplementedError(
        f"no harness named {name!r} ships with this skill (bundled: mock, "
        f"{', '.join(INSPECT_SWE_AGENTS)}). Write one (a module with make_harness(name) "
        f"returning a Harness) and pass it with --harness-module. "
        f"See {BUILD_GUIDE}, step 2.")


class EvidenceScorer(Scorer):
    def __init__(self):
        import evidence_scorer
        self.module = evidence_scorer

    def score(self, task: dict, run: dict) -> dict:
        return self.module.score(task, run)


def get_scorer(name: str) -> Scorer:
    if name == "mock":
        return MockScorer()
    if name == "evidence":
        return EvidenceScorer()
    if name.endswith(".py"):
        return ModuleScorer(name)
    raise NotImplementedError(
        f"no scorer named {name!r} ships with this skill (bundled: mock, evidence). Pass "
        f"--scorer <your_scorer.py> "
        f"defining score(task, run). See {BUILD_GUIDE}, step 3.")


def check_outcome(task: dict, verdict: dict) -> str:
    """The verdict's outcome if it is legal for this task kind, else 'unscored'."""
    allowed = OUTCOMES.get(task["kind"], ())
    outcome = (verdict or {}).get("outcome")
    return outcome if outcome in allowed or outcome in NO_VERDICT else "unscored"
