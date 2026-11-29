"""The repository's skills follow the Agent Skills specification (skills-ref, ADR-0007 of the repository)."""
import os, subprocess
from pathlib import Path

import pytest
from skills_ref.validator import validate

ROOT = Path(__file__).resolve().parent.parent
TRACKED = sorted({Path(f).parent for f in subprocess.run(["git", "ls-files", ".claude/skills"], cwd=ROOT, capture_output=True,
                                                          text=True).stdout.split() if f.endswith("SKILL.md")})


def test_the_repository_tracks_its_skills():
    assert {p.name for p in TRACKED} >= {"bank-curation", "theme-curation"}


@pytest.mark.parametrize("skill", TRACKED, ids=lambda p: p.name)
def test_each_skill_follows_the_specification(skill):
    assert validate(ROOT / skill) == []
    text = (ROOT / skill / "SKILL.md").read_text(encoding="utf-8")
    front = text.split("---")[1]
    assert "compatibility:" in front, "say where the skill works and what it needs"
    tools = next(l for l in front.splitlines() if l.startswith("allowed-tools:")).split(":", 1)[1]
    assert "," not in tools, "allowed-tools is a space-separated list"


def test_a_misnamed_skill_is_refused(tmp_path):
    d = tmp_path / "bank-curation"; d.mkdir()
    (d / "SKILL.md").write_text("---\nname: autre-nom\ndescription: Essai.\n---\nCorps.\n")
    assert any("name" in e.lower() for e in validate(d))
