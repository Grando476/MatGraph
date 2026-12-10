"""Tier 1 (engineering) tests for the human-in-the-loop record.

Covers the register's `human_notes` + `accepted` status (the human's voice, captured by the author
skill and the /evaluate human-review step) and the author-preferences file that promotes recurring
opinions into standing rules. See docs/authoring-workflow.md § "Human review".
"""

from pathlib import Path
from typing import Any

import pytest

from mathpdf.qa.preferences import load_rules, validate_preferences
from mathpdf.qa.subtemat_register import RegisterEntry, validate_register

pytestmark = pytest.mark.engineering

ROOT = Path(__file__).resolve().parents[2]
SERIES_KEY = "input/test_series.json"
CURRICULUM = {SERIES_KEY: {("Potęgi", "Notacja wykładnicza")}}
STEM = "potegi/notacja-wykladnicza/detail/notacja-wykladnicza"


def _entry(status: str = "evaluated_pass", **extra: Any) -> dict[str, Any]:
    entry: dict[str, Any] = {
        "series": SERIES_KEY,
        "temat": "Potęgi",
        "subtemat": "Notacja wykładnicza",
        "stem": STEM,
        "status": status,
        "revision": 2,
        "authored": {"date": "2026-09-28", "by": "/author-subtemat session"},
    }
    if status != "authored":
        verdict = "fail" if status == "evaluated_fail" else "pass"
        entry["evaluation"] = {
            "date": "2026-09-28",
            "by": "/evaluate session",
            "verdict": verdict,
            "report": f"build/{STEM}.evaluation.md",
        }
    entry.update(extra)
    return entry


def _note(kind: str = "feedback", revision: int = 2, **extra: Any) -> dict[str, Any]:
    note = {
        "date": "2026-09-28",
        "source": "evaluation-session",
        "kind": kind,
        "revision": revision,
        "note": "Za trudne przykłady w drugiej części.",
    }
    note.update(extra)
    return note


def _acceptance() -> dict[str, Any]:
    return {"date": "2026-09-29", "by": "human"}


def _problems(entry: dict[str, Any]) -> list[str]:
    return validate_register({"entries": [entry]}, curriculum=CURRICULUM)


# --- human notes ----------------------------------------------------------------------------


def test_entry_with_human_notes_is_valid() -> None:
    notes = [_note("decision", 1, source="author-session"), _note("change_request"), _note()]
    assert _problems(_entry(human_notes=notes)) == []


@pytest.mark.parametrize(
    ("field", "value"),
    [("kind", "opinion"), ("source", "somewhere"), ("note", " "), ("date", "yesterday"),
     ("revision", 3), ("revision", 0)],
)
def test_rejects_malformed_note(field: str, value: object) -> None:
    note = _note()
    note[field] = value
    problems = _problems(_entry(human_notes=[note]))
    assert any(f"human_notes[0].{field}" in p for p in problems), problems


def test_rejects_non_array_notes() -> None:
    assert any("human_notes" in p for p in _problems(_entry(human_notes={"note": "x"})))


# --- acceptance -----------------------------------------------------------------------------


def test_accepted_entry_with_acceptance_is_valid() -> None:
    assert _problems(_entry("accepted", acceptance=_acceptance(), human_notes=[_note()])) == []


def test_accepted_requires_an_acceptance_block() -> None:
    assert any("acceptance" in p for p in _problems(_entry("accepted")))


def test_acceptance_only_allowed_on_accepted_entries() -> None:
    assert any("only an 'accepted'" in p for p in _problems(_entry(acceptance=_acceptance())))


def test_cannot_accept_a_failed_document() -> None:
    entry = _entry("accepted", acceptance=_acceptance())
    entry["evaluation"]["verdict"] = "fail"
    assert any("evaluation.verdict" in p for p in _problems(entry))


def test_cannot_accept_with_an_open_change_request() -> None:
    entry = _entry("accepted", acceptance=_acceptance(), human_notes=[_note("change_request")])
    assert any("open human change request" in p for p in _problems(entry))


def test_change_request_from_an_earlier_revision_is_closed() -> None:
    notes = [_note("change_request", revision=1)]  # entry is on revision 2: fix round happened
    assert _problems(_entry("accepted", acceptance=_acceptance(), human_notes=notes)) == []


def test_open_change_requests_property() -> None:
    entry = RegisterEntry(
        series=SERIES_KEY, temat="Potęgi", subtemat="Notacja wykładnicza", stem=STEM,
        status="evaluated_pass", revision=2, authored={}, evaluation=None, acceptance=None,
        human_notes=[_note("change_request", 1), _note("change_request", 2), _note("decision", 2)],
    )
    assert [n["revision"] for n in entry.open_change_requests] == [2]


# --- the checked-in files -------------------------------------------------------------------


def test_checked_in_preferences_file_is_valid() -> None:
    path = ROOT / "state" / "author-preferences.md"
    assert validate_preferences(path.read_text(encoding="utf-8")) == []
    assert isinstance(load_rules(path), list)


def test_preferences_accepts_well_formed_rules() -> None:
    text = (
        "# t\n\n## Standing preferences\n\n"
        "- [2026-09-28] Theory stays under two pages — source: potegi/notacja-wykladnicza\n"
    )
    assert validate_preferences(text) == []


def test_preferences_rejects_malformed_bullets_and_missing_heading() -> None:
    assert validate_preferences("no heading here")
    bad = "## Standing preferences\n- prefer short theory\n"
    assert any("line 2" in p for p in validate_preferences(bad))
