"""Tier 1 (engineering) integrity tests for the Claude Code role skills.

The skills (.claude/skills/*/SKILL.md) are pipeline machinery — the author (maker) and evaluate
(checker) roles of docs/authoring-workflow.md. These tests keep them from rotting: frontmatter
stays valid, and every repo file a skill tells its role to read must actually exist.
"""

import re
from pathlib import Path

import pytest

pytestmark = pytest.mark.engineering

ROOT = Path(__file__).resolve().parents[2]
SKILLS_DIR = ROOT / ".claude" / "skills"
SKILL_FILES = sorted(SKILLS_DIR.glob("*/SKILL.md"))

# Repo-relative paths a skill may reference; build/ is runtime output and .venv is local-only.
_REF_PATTERN = re.compile(
    r"\b(?:docs|state|scripts|src|samples|input|good_examples|golden_blocks)/[A-Za-z0-9_.\-/*]+"
)


def _frontmatter(text: str) -> dict[str, str]:
    match = re.match(r"\A---\n(.*?)\n---\n", text, re.DOTALL)
    assert match, "SKILL.md must start with a --- frontmatter block"
    fields: dict[str, str] = {}
    for line in match.group(1).splitlines():
        key, _, value = line.partition(":")
        if value:
            fields[key.strip()] = value.strip()
    return fields


def test_expected_role_skills_exist() -> None:
    names = {f.parent.name for f in SKILL_FILES}
    # the maker and checker roles of docs/authoring-workflow.md
    assert {"author-subtemat", "evaluate", "compare-blocks"} <= names


@pytest.mark.parametrize("skill_file", SKILL_FILES, ids=lambda f: f.parent.name)
def test_frontmatter_is_valid(skill_file: Path) -> None:
    fields = _frontmatter(skill_file.read_text(encoding="utf-8"))
    assert fields.get("name") == skill_file.parent.name
    assert len(fields.get("description", "")) > 40  # a real trigger description, not a stub


@pytest.mark.parametrize("skill_file", SKILL_FILES, ids=lambda f: f.parent.name)
def test_referenced_repo_paths_exist(skill_file: Path) -> None:
    text = skill_file.read_text(encoding="utf-8")
    missing = []
    for token in _REF_PATTERN.findall(text):
        token = token.rstrip(".")  # sentence-final punctuation
        if "*" in token or "<" in token:
            continue  # glob or placeholder, not a concrete path
        if not (ROOT / token).exists():
            missing.append(token)
    assert not missing, f"{skill_file.parent.name} references nonexistent paths: {missing}"


def test_evaluate_skill_enforces_independence() -> None:
    text = (SKILLS_DIR / "evaluate" / "SKILL.md").read_text(encoding="utf-8")
    assert "fresh session" in text.lower()  # must refuse to grade its own authoring session
    assert "state/evaluator-rubric.md" in text  # grades against the rubric contract
    assert "evaluation.md" in text  # writes the sibling report


def test_author_skill_points_at_sidecar_contract() -> None:
    text = (SKILLS_DIR / "author-subtemat" / "SKILL.md").read_text(encoding="utf-8")
    assert "docs/authoring-workflow.md" in text
    assert "answers sidecar" in text.lower() or "answer sidecar" in text.lower()


def test_evaluate_skill_has_the_recurring_human_review_step() -> None:
    text = (SKILLS_DIR / "evaluate" / "SKILL.md").read_text(encoding="utf-8")
    assert "## 8. Human review" in text
    assert "<stem> review" in text  # re-runnable on its own
    assert "state/author-preferences.md" in text
    assert "human_notes" in text and "acceptance" in text
    assert "Never record a waiver for a mathematical error" in text  # correctness can't be waived


def test_author_skill_reads_and_writes_the_human_record() -> None:
    text = (SKILLS_DIR / "author-subtemat" / "SKILL.md").read_text(encoding="utf-8")
    assert "state/author-preferences.md" in text  # standing rules are loaded before writing
    assert "human_notes" in text  # change requests read on a fix round; decisions written
    assert "must-address" in text


def test_compare_blocks_skill_keeps_the_human_as_sole_judge() -> None:
    text = (SKILLS_DIR / "compare-blocks" / "SKILL.md").read_text(encoding="utf-8")
    assert "docs/block-preference-loop.md" in text
    assert "scripts/compare_blocks.py" in text  # all state changes go through the validated CLI
    assert "never rank" in text and "only judge" in text
    assert "Do not compile anything" in text  # parallel lualatex OOM-crashed WSL (2026-10-04)
    assert "explicit yes" in text  # golden promotion needs the human's consent


def test_author_and_evaluate_skills_read_golden_blocks() -> None:
    for skill in ("author-subtemat", "evaluate"):
        text = (SKILLS_DIR / skill / "SKILL.md").read_text(encoding="utf-8")
        assert "golden_blocks/registry.json" in text, skill
