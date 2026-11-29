"""The repository's skills follow the Agent Skills specification (skills-ref, ADR-0007 of the repository)."""
import os, re, subprocess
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
    assert "\nallowed-tools:\n" in front, "allowed-tools is a YAML list, one exact rule per item"


@pytest.mark.parametrize("skill", TRACKED, ids=lambda p: p.name)
def test_each_skill_asks_for_the_least_it_needs(skill):
    front = (ROOT / skill / "SKILL.md").read_text(encoding="utf-8").split("---")[1]
    rules = [l.strip()[2:] for l in front.split("allowed-tools:\n", 1)[1].splitlines() if l.startswith("  - ")]
    broad = [r for r in rules if re.fullmatch(r"Bash\(\S+(:\*)?\)", r) or r in ("Bash", "Edit", "Write") or r.startswith("Edit(**")]
    assert rules and not broad, "rules too broad, name the command: %s" % broad


def test_a_misnamed_skill_is_refused(tmp_path):
    d = tmp_path / "bank-curation"; d.mkdir()
    (d / "SKILL.md").write_text("---\nname: autre-nom\ndescription: Essai.\n---\nCorps.\n")
    assert any("name" in e.lower() for e in validate(d))
