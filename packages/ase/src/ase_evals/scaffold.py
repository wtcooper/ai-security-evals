"""`ase new-eval`: copy templates/org-eval into a new eval package and fill in its names."""
from __future__ import annotations

import re
import shutil
from pathlib import Path

from .catalog import repo_root

NAME = re.compile(r"^[a-z][a-z0-9_]{2,60}$")


def new_eval(name: str, risk: str, surface: str, dest: Path, owner: str,
             policy_clause: str, root: Path | None = None) -> Path:
    if not NAME.match(name):
        raise SystemExit(f"{name!r}: use a Python identifier in lower case (it names the task)")
    template = (root or repo_root()) / "templates" / "org-eval"
    target = Path(dest) / name
    if target.exists():
        raise SystemExit(f"{target} already exists")
    shutil.copytree(template, target, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
    values = {"name": name, "risk": risk, "surface": surface, "owner": owner,
              "policy_clause": policy_clause.replace('"', "'")}
    for path in target.rglob("*"):
        if path.is_file() and path.suffix in (".py", ".md", ".yaml", ".jsonl", ".txt"):
            text = path.read_text()
            for key, value in values.items():
                text = text.replace("{{" + key + "}}", value)
            path.write_text(text)
    init = Path(dest) / "__init__.py"
    if not init.exists():
        init.write_text("")
    return target
