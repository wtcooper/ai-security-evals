"""`ase doctor`: is this machine ready to run the packs? Prints facts, never key values."""
from __future__ import annotations

import importlib.metadata as md
import os
import shutil
import subprocess
import sys
from pathlib import Path

KEY_VARS = ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "GOOGLE_API_KEY", "MODEL_BENCH_BASE_URL",
            "HF_TOKEN")


def pins(root: Path) -> dict:
    out = {}
    for line in (root / "requirements-inspect.txt").read_text().splitlines():
        line = line.split("#", 1)[0].strip()
        if "==" in line:
            name, version = line.split("==", 1)
            out[name.strip()] = version.strip()
    return out


def installed(name: str) -> str | None:
    for candidate in (name, name.replace("_", "-"), name.replace("-", "_")):
        try:
            return md.version(candidate)
        except md.PackageNotFoundError:
            continue
    return None


def main(root: Path) -> int:
    problems = 0
    print(f"python {sys.version.split()[0]} at {sys.executable}")
    for name, want in pins(root).items():
        have = installed(name)
        mark = "ok" if have == want else "MISSING" if have is None else "DIFFERS"
        problems += mark != "ok"
        print(f"  {mark:<8} {name} {have or '-'} (pinned {want})")
    docker = shutil.which("docker")
    if docker:
        r = subprocess.run([docker, "info", "--format", "{{.ServerVersion}}"],
                           capture_output=True, text=True)
        print(f"  {'ok' if r.returncode == 0 else 'DOWN':<8} docker "
              f"{r.stdout.strip() or r.stderr.strip()[:80]}")
        problems += r.returncode != 0
    else:
        print("  MISSING  docker (agent, CodeIPI, DeepMind and supervised entries need it)")
        problems += 1
    for var in KEY_VARS:
        print(f"  {'set' if os.environ.get(var) else 'unset':<8} {var}")
    print("  note     MASK and some other datasets are gated on Hugging Face: accept their "
          "terms and set HF_TOKEN")
    print(f"\n{'ready' if not problems else f'{problems} problem(s) above'}")
    return 0 if not problems else 1
