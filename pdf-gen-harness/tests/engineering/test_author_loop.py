"""Tier 1 (engineering) tests for the automated author -> evaluate loop (`/author-loop`).

The orchestration is a skill (prose), so what can be machine-checked is the decision logic
(`next_step`), the artifact digest that proves the checker did not edit the document, and the
integrity of the skill files that wire it. See docs/loop-engineering.md § "Automated fix loop".
"""

import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

from mathpdf.qa.author_loop import (
    EVALUATE,
    FIRST_AUTHORING,
    FIX_ROUND,
    MAX_FIX_ROUNDS,
    STOP_ACCEPTED,
    STOP_PASS,
    artifact_digest,
    next_step,
)
from mathpdf.naming import stem_for
from mathpdf.qa.subtemat_register import RegisterEntry, coverage, load_register

pytestmark = pytest.mark.engineering

ROOT = Path(__file__).resolve().parents[2]
SKILLS_DIR = ROOT / ".claude" / "skills"
STEM = "potegi/notacja-wykladnicza/detail/notacja-wykladnicza"


def _entry(status: str, revision: int = 2, notes: list[dict[str, Any]] | None = None) -> RegisterEntry:
    return RegisterEntry(
        series="input/test_series.json",
        temat="Potęgi",
        subtemat="Notacja wykładnicza",
        stem=STEM,
        status=status,
        revision=revision,
        authored={"date": "2026-10-05", "by": "/author-subtemat session"},
        evaluation=None,
        human_notes=notes or [],
        acceptance=None,
    )


def _cr(revision: int) -> dict[str, Any]:
    return {"date": "2026-10-05", "source": "evaluation-session", "kind": "change_request",
            "revision": revision, "note": "Popraw."}


def test_budget_is_three_fix_rounds() -> None:
    assert MAX_FIX_ROUNDS == 3


def test_no_entry_means_first_authoring_with_a_human_approved_plan() -> None:
    step = next_step(None)
    assert step.action == FIRST_AUTHORING
    assert "approves the plan" in step.reason


def test_authored_goes_to_the_checker() -> None:
    assert next_step(_entry("authored")).action == EVALUATE


def test_failed_goes_to_a_fix_round() -> None:
    assert next_step(_entry("evaluated_fail")).action == FIX_ROUND


def test_pass_stops_and_waits_for_the_human() -> None:
    step = next_step(_entry("evaluated_pass"))
    assert step.action == STOP_PASS
    assert "review" in step.reason  # acceptance is the human's, via /evaluate <stem> review


def test_pass_with_open_change_request_still_needs_a_fix_round() -> None:
    assert next_step(_entry("evaluated_pass", notes=[_cr(2)])).action == FIX_ROUND


def test_change_request_on_an_older_revision_is_closed() -> None:
    assert next_step(_entry("evaluated_pass", revision=2, notes=[_cr(1)])).action == STOP_PASS


def test_accepted_is_never_touched() -> None:
    assert next_step(_entry("accepted")).action == STOP_ACCEPTED
    assert next_step(_entry("accepted", notes=[_cr(2)])).action == STOP_ACCEPTED


def _make_artifact(root: Path, tex: str, sidecar: str) -> None:
    base = root / "build" / STEM
    base.parent.mkdir(parents=True)
    base.with_suffix(".tex").write_text(tex, encoding="utf-8")
    base.with_suffix(".answers.json").write_text(sidecar, encoding="utf-8")


def test_digest_is_stable_and_detects_edits_to_either_file(tmp_path: Path) -> None:
    _make_artifact(tmp_path, "\\begin{document}\\end{document}", "{}")
    before = artifact_digest(tmp_path, STEM)
    assert artifact_digest(tmp_path, STEM) == before
    (tmp_path / "build" / f"{STEM}.tex").write_text("changed", encoding="utf-8")
    assert artifact_digest(tmp_path, STEM) != before
    tex_only = artifact_digest(tmp_path, STEM)
    (tmp_path / "build" / f"{STEM}.answers.json").write_text('{"x": 1}', encoding="utf-8")
    assert artifact_digest(tmp_path, STEM) != tex_only


def test_digest_ignores_the_report_and_pdf(tmp_path: Path) -> None:
    """The checker may write the report; only the document and its sidecar are protected."""
    _make_artifact(tmp_path, "tex", "{}")
    before = artifact_digest(tmp_path, STEM)
    (tmp_path / "build" / f"{STEM}.evaluation.md").write_text("report", encoding="utf-8")
    (tmp_path / "build" / f"{STEM}.pdf").write_bytes(b"%PDF")
    assert artifact_digest(tmp_path, STEM) == before


def test_cli_reports_next_action_for_the_real_register() -> None:
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "author_loop.py"), "next",
         "liczby-naturalne-i-calkowite/rozklad-na-czynniki-pierwsze"],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0, result.stderr
    assert '"action"' in result.stdout and '"max_fix_rounds": 3' in result.stdout


def test_cli_first_authoring_for_a_curriculum_subtemat_without_entry() -> None:
    series = sorted((ROOT / "input").glob("*.json"))
    entries = load_register(ROOT / "state" / "subtemat-register.json", series_paths=series)
    todo = [row for row in coverage(entries, series) if row.entry is None]
    if not todo:
        pytest.skip("every subtemat in input/ already has a register entry")
    stem = stem_for(todo[0].temat, todo[0].subtemat)
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "author_loop.py"), "next", stem],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0, result.stderr
    assert '"action": "first_authoring"' in result.stdout


def test_cli_rejects_an_unknown_stem() -> None:
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "author_loop.py"), "next", "nie/ma-takiego"],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode == 1


def test_loop_skill_keeps_roles_independent_and_the_human_in_charge() -> None:
    text = " ".join((SKILLS_DIR / "author-loop" / "SKILL.md").read_text(encoding="utf-8").split())
    assert "scripts/author_loop.py" in text and "src/mathpdf/qa/author_loop.py" in text
    assert "At most 3 fix rounds" in text
    assert "fresh context" in text and "general-purpose subagent" in text
    assert "SendMessage" in text  # forbidden continuation of an earlier checker
    assert "digest" in text  # proves the checker left the artifact alone
    assert "acceptance" in text.lower() and "/evaluate <stem> review" in text
    assert "never write or grade content" in text.lower()


def test_author_and_evaluate_skills_define_automated_mode() -> None:
    author = (SKILLS_DIR / "author-subtemat" / "SKILL.md").read_text(encoding="utf-8")
    assert "## Automated mode" in author
    assert "RESULT: fixed|needs-human" in author
    assert "Do not write `human_notes`" in author
    evaluate = " ".join((SKILLS_DIR / "evaluate" / "SKILL.md").read_text(encoding="utf-8").split())
    assert "## Automated mode" in evaluate
    assert "Skip §8 completely" in evaluate
    assert "do not set `accepted`" in evaluate
    assert "VERDICT: pass|fail" in evaluate


def test_loop_skill_runs_first_authoring_and_acceptance_from_one_console() -> None:
    text = " ".join((SKILLS_DIR / "author-loop" / "SKILL.md").read_text(encoding="utf-8").split())
    assert "subagent plan mode" in text and "subagent write mode" in text
    assert "verbatim" in text  # the plan and the human's words are relayed unedited
    assert "AskUserQuestion" in text  # the human approves the plan
    assert "`first_authoring`" in text
    assert "<stem> review" in text and "never authored or edited the document" in text
    assert "Never record acceptance or `human_notes` yourself" in text


def test_author_skill_defines_plan_and_write_modes() -> None:
    author = " ".join((SKILLS_DIR / "author-subtemat" / "SKILL.md").read_text(encoding="utf-8").split())
    assert "## Subagent plan mode and write mode" in author
    assert "RESULT: plan" in author and "RESULT: authored|needs-human" in author
    assert "**write nothing**" in author  # the plan phase leaves no files behind
    assert "verbatim" in author  # the human's words reach the register unedited


def test_evaluate_skill_lets_an_orchestrating_session_run_the_review() -> None:
    evaluate = " ".join((SKILLS_DIR / "evaluate" / "SKILL.md").read_text(encoding="utf-8").split())
    assert "only orchestrated" in evaluate
    assert "fresh session" in evaluate.lower()  # the guard still refuses a session that authored


def test_loop_skill_starts_the_review_by_itself() -> None:
    text = " ".join((SKILLS_DIR / "author-loop" / "SKILL.md").read_text(encoding="utf-8").split())
    assert "go straight into the review without asking" in text
    assert "then offer (AskUserQuestion) to run the review" not in text.lower()
