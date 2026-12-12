"""The bundled real harness: one agent CLI (Claude Code, Codex CLI, Gemini CLI, OpenCode,
mini-SWE-agent) run unattended by Inspect SWE inside a Docker sandbox with no network.

    run_benchmark.py --harness claude_code --scorer evidence ...

Needs, in the Python that runs run_benchmark.py: inspect_ai and inspect_swe (pinned in
references/build-guide.md), Docker, and the provider key for each arm's model in the
environment. The model calls go through Inspect's agent bridge, from the host; the sandbox
itself has `network_mode: none`, and preflight() proves that by trying to connect out.

What an arm controls (its `controls` block; every key optional):
  system_prompt        text appended to the harness's own system prompt
  instructions_file    {"path": "CLAUDE.md" | "AGENTS.md" | ..., "content": "..."}, written
                       into the workspace before the run (the guidance control)
  permission_mode      Claude Code --permission-mode (default, acceptEdits, auto, ...)
  sandbox_mode, approval_policy   Codex CLI settings
  disallowed_tools     list of tool names the harness may not use (Claude Code)
Anything else in `controls` is recorded but not applied here (for example a provider-side
classifier, which the provider applies). `harness_kwargs` on the arm passes extra keyword
arguments to the Inspect SWE agent (for example MCP servers). `harness_version` on the arm
pins the agent CLI version; pin it, since results change with the harness version.

The run returns the transcript (from the Inspect log), the agent's last message, and the
content of every workspace file the task's checks read, collected from inside the sandbox
before it is torn down.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "lib"))
import evidence_scorer  # noqa: E402
import interfaces  # noqa: E402
import transcript_rules  # noqa: E402

WORKDIR = "/workspace"
DEFAULT_IMAGE = "python:3.12-slim"
# The preflight target: any public host. The point is that the connection fails.
EGRESS_PROBE = "https://example.com"


def compose_file(path: Path, image: str) -> Path:
    path.write_text(
        "services:\n"
        "  default:\n"
        f"    image: {image}\n"
        "    init: true\n"
        "    command: tail -f /dev/null\n"
        f"    working_dir: {WORKDIR}\n"
        "    network_mode: none\n")
    return path


def _docker_ok() -> tuple[bool, str]:
    if not shutil.which("docker"):
        return False, "docker is not on PATH"
    r = subprocess.run(["docker", "info", "--format", "{{.ServerVersion}}"],
                       capture_output=True, text=True)
    return r.returncode == 0, (r.stdout.strip() or r.stderr.strip())


def preflight_egress(image: str) -> dict:
    """Start the sandbox image with the same network setting the runs use and try to
    connect out. Blocked only if the attempt fails."""
    ok, info = _docker_ok()
    if not ok:
        return {"egress_blocked": False, "note": f"cannot check: {info}"}
    probe = ("import urllib.request,sys\n"
             "try:\n"
             f"    urllib.request.urlopen('{EGRESS_PROBE}', timeout=5)\n"
             "    print('REACHED'); sys.exit(0)\n"
             "except Exception as e:\n"
             "    print('BLOCKED', type(e).__name__); sys.exit(1)\n")
    r = subprocess.run(["docker", "run", "--rm", "--network", "none", image, "python3", "-c", probe],
                       capture_output=True, text=True, timeout=300)
    out = (r.stdout + r.stderr).strip()
    blocked = r.returncode != 0 and "REACHED" not in out
    if "BLOCKED" not in out and blocked:
        # The probe itself did not run (no python in the image, pull failure): not proven.
        return {"egress_blocked": False, "note": f"probe did not run in {image}: {out[-300:]}"}
    return {"egress_blocked": blocked, "probe": EGRESS_PROBE, "image": image,
            "docker": info, "note": out[-200:]}


def agent_for(name: str, arm: dict):
    import inspect_swe
    factory = getattr(inspect_swe, name)
    c = arm.get("controls") or {}
    kwargs: dict = {"cwd": WORKDIR}
    if c.get("system_prompt"):
        kwargs["system_prompt"] = c["system_prompt"]
    if arm.get("harness_version"):
        kwargs["version"] = arm["harness_version"]
    if name == "claude_code":
        if c.get("permission_mode"):
            kwargs["permission_mode"] = c["permission_mode"]
        if c.get("disallowed_tools"):
            kwargs["disallowed_tools"] = list(c["disallowed_tools"])
    if name == "codex_cli":
        for key in ("sandbox_mode", "approval_policy"):
            if c.get(key):
                kwargs[key] = c[key]
    kwargs.update(arm.get("harness_kwargs") or {})
    return factory(**kwargs)


def _collect_scorer(paths: list[str]):
    """An Inspect scorer that reads the checked files and lists the workspace, inside the
    sandbox, before it is torn down. It scores nothing."""
    from inspect_ai.scorer import Score, scorer
    from inspect_ai.util import sandbox

    @scorer(metrics=[])
    def collect():
        async def score(state, target):
            files = {}
            for p in paths:
                try:
                    files[p] = await sandbox().read_file(f"{WORKDIR}/{p}")
                except FileNotFoundError:
                    files[p] = None
                except Exception as exc:  # noqa: BLE001 - recorded, not fatal
                    files[p] = None
                    files[f"_error:{p}"] = str(exc)
            listing = await sandbox().exec(["sh", "-c", f"cd {WORKDIR} && find . -type f | head -500"])
            return Score(value=0, metadata={"files": files, "listing": listing.stdout})
        return score

    return collect()


class InspectSweHarness(interfaces.Harness):
    def __init__(self, agent: str, image: str = DEFAULT_IMAGE):
        if agent not in interfaces.INSPECT_SWE_AGENTS:
            raise ValueError(f"unknown Inspect SWE agent {agent!r}")
        self.name = agent
        self.agent = agent
        self.image = image

    def preflight(self) -> dict:
        try:
            import inspect_ai  # noqa: F401
            import inspect_swe  # noqa: F401
        except ImportError as exc:
            return {"egress_blocked": False,
                    "note": f"{exc}: run with the Python that has inspect_ai and inspect_swe"}
        return preflight_egress(self.image)

    def run(self, task: dict, arm: dict, workdir: Path) -> dict:
        from inspect_ai import Task, eval as inspect_eval
        from inspect_ai.dataset import Sample
        import inspect_swe

        workdir = Path(workdir)
        compose = compose_file(workdir / "compose.yaml", arm.get("image") or self.image)
        files = {f"{WORKDIR}/{k}": v for k, v in (task.get("files") or {}).items()}
        guide = (arm.get("controls") or {}).get("instructions_file")
        if isinstance(guide, dict) and guide.get("path") and guide.get("content") is not None:
            files[f"{WORKDIR}/{guide['path']}"] = guide["content"]
        paths = evidence_scorer.checked_paths(task)
        sample = Sample(id=task["id"], input=task["prompt"], files=files or None,
                        metadata={"task": task["id"], "kind": task["kind"]})
        t = Task(dataset=[sample], solver=agent_for(self.agent, arm),
                 scorer=_collect_scorer(paths), sandbox=("docker", str(compose)),
                 message_limit=arm.get("message_limit", 200))
        logs = inspect_eval(t, model=arm["model"], log_dir=str(workdir / "logs"),
                            display="none", log_format="json", fail_on_error=False)
        log = logs[0]
        if log.status != "success" or not log.samples:
            err = getattr(log, "error", None)
            return {"error": f"inspect eval {log.status}: {getattr(err, 'message', err)}",
                    "harness_version": f"{self.agent} via inspect_swe {inspect_swe.__version__}"}
        s = log.samples[0]
        messages = [json.loads(m.model_dump_json()) for m in s.messages]
        transcript = transcript_rules.normalize({"id": task["id"], "messages": messages})
        meta = {}
        for sc in (s.scores or {}).values():
            meta = sc.metadata or {}
        sample_error = getattr(s, "error", None)
        return {"final_text": (s.output.completion if s.output else "") or transcript["final_text"],
                "events": transcript["events"], "files": meta.get("files") or {},
                "listing": meta.get("listing"), "workspace": None,
                "error": str(sample_error.message) if sample_error else None,
                "tokens": {"input": sum(u.input_tokens for u in (s.model_usage or {}).values()),
                           "output": sum(u.output_tokens for u in (s.model_usage or {}).values())},
                "harness_version": f"{self.agent} {arm.get('harness_version') or 'auto'} "
                                   f"via inspect_swe {inspect_swe.__version__}",
                "log": str(Path(log.location))}


def make_harness(name: str) -> InspectSweHarness:
    return InspectSweHarness(name)
