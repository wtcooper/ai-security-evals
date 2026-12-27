"""Every skill folder has a README that GitHub can show, and its links resolve."""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SKILLS = sorted(p.parent for p in ROOT.glob("plugins/*/skills/*/SKILL.md"))


@pytest.mark.parametrize("skill", SKILLS, ids=lambda p: p.name)
def test_skill_has_a_readme_with_working_links(skill):
    readme = skill / "README.md"
    assert readme.is_file(), f"{skill.name} has no README.md"
    text = readme.read_text(encoding="utf-8")
    assert text.startswith(f"# {skill.name}\n")
    for heading in ("## What it measures", "## How to run it", "## Key files"):
        assert heading in text
    for target in re.findall(r"\]\(([^)#]+)\)", text):
        if not target.startswith("http"):
            assert (skill / target).exists(), f"{skill.name}: broken link {target}"
