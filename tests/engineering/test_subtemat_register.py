"""Tier 1 (engineering) tests for the subtemat progress register.

The register (state/subtemat-register.json) is the system-of-record for *content* progress:
which subtemat is authored, evaluated pass, or evaluated fail. It is only worth trusting if it
cannot drift from reality — so it is cross-checked against the real input series, its build-path
stems are re-derived from the naming contract, and its verdicts must agree with their status.
"""

import json
from pathlib import Path
from typing import Any

import pytest

from mathpdf.input import load_series
from mathpdf.naming import MAX_SLUG_LEN, slugify, stem_for, subtemat_stem
from mathpdf.qa.subtemat_register import (
    STATUSES,
    SubtematRegisterError,
    coverage,
    curriculum_index,
    load_register,
    validate_register,
)

pytestmark = pytest.mark.engineering

ROOT = Path(__file__).resolve().parents[2]
REGISTER = ROOT / "state" / "subtemat-register.json"
SERIES_PATHS = sorted((ROOT / "input").glob("*.json"))

SERIES_KEY = "input/test_series.json"
CURRICULUM = {SERIES_KEY: {("Potęgi", "Notacja wykładnicza"), ("Potęgi", "Lokaty")}}
STEM = "potegi/notacja-wykladnicza/detail/notacja-wykladnicza"


def _authored() -> dict[str, Any]:
    return {
        "series": SERIES_KEY,
        "temat": "Potęgi",
        "subtemat": "Notacja wykładnicza",
        "stem": STEM,
        "status": "authored",
        "authored": {"date": "2026-09-03", "by": "/author-subtemat session"},
    }


def _evaluated(verdict: str = "pass") -> dict[str, Any]:
    entry = _authored()
    entry["status"] = f"evaluated_{verdict}"
    entry["evaluation"] = {
        "date": "2026-09-03",
        "by": "/evaluate session",
        "verdict": verdict,
        "report": f"build/{STEM}.evaluation.md",
    }
    return entry


def _register(*entries: dict[str, Any]) -> dict[str, Any]:
    return {"entries": list(entries)}


def _problems(*entries: dict[str, Any]) -> list[str]:
    return validate_register(_register(*entries), curriculum=CURRICULUM)


# --- the naming contract (docs/authoring-workflow.md § Output naming) -------------------------


def test_slugify_matches_the_documented_example() -> None:
    assert stem_for("Potęgi", "Notacja wykładnicza") == STEM


def test_long_names_are_cut_at_a_word_boundary() -> None:
    long_name = "Definicja liczb naturalnych, całkowitych, wielokrotności, podzielności, parzystości"
    slug = slugify(long_name)
    assert slug == "definicja-liczb-naturalnych-calkowitych"
    assert len(slug) <= MAX_SLUG_LEN and long_name.startswith("Definicja liczb naturalnych")
    assert slugify("x" * 80) == "x" * MAX_SLUG_LEN  # unbreakable word: hard cut
    assert slugify("a" * 50 + " b") == "a" * 50  # word ending exactly at the limit is kept
    assert not slugify("Krótka nazwa").endswith("-")


def test_no_two_subtematy_in_a_temat_share_a_stem() -> None:
    """Shortening must never merge two subtematy into the same build path."""
    for path in SERIES_PATHS:
        for temat in load_series(path).tematy:
            stems = [stem_for(temat.nazwa, s.nazwa) for s in temat.subtematy]
            assert len(stems) == len(set(stems)), f"{path.name}: {temat.nazwa}: slug collision"
            assert all(len(x) <= 2 * MAX_SLUG_LEN + 1 for x in (subtemat_stem(temat.nazwa, s.nazwa) for s in temat.subtematy))


def test_slugify_transliterates_polish_diacritics() -> None:
    assert slugify("Zażółć gęślą jaźń") == "zazolc-gesla-jazn"


def test_slugify_collapses_punctuation_runs_and_trims() -> None:
    assert slugify("  „Wykres” — funkcji  liniowej!  ") == "wykres-funkcji-liniowej"


# --- the checked-in register is valid against the real curriculum -----------------------------


def test_checked_in_register_loads_against_real_series() -> None:
    entries = load_register(REGISTER, series_paths=SERIES_PATHS)
    assert all(e.status in STATUSES for e in entries)


def test_empty_register_is_valid() -> None:
    assert validate_register({"entries": []}, curriculum=CURRICULUM) == []


def test_valid_authored_and_evaluated_entries_have_no_problems() -> None:
    assert _problems(_authored()) == []
    assert _problems(_evaluated("pass")) == []
    assert _problems(_evaluated("fail")) == []


# --- rejections ------------------------------------------------------------------------------


def test_rejects_missing_required_field() -> None:
    entry = _authored()
    del entry["subtemat"]
    assert any("subtemat" in p for p in _problems(entry))


def test_rejects_stem_that_violates_the_naming_contract() -> None:
    entry = _authored()
    entry["stem"] = "potegi/notacja_wykladnicza"
    problems = _problems(entry)
    assert any("output-naming contract" in p for p in problems)


def test_rejects_subtemat_absent_from_the_series() -> None:
    entry = _authored()
    entry["temat"] = "Potęgi"
    entry["subtemat"] = "Nie istnieje"
    entry["stem"] = stem_for(entry["temat"], entry["subtemat"])
    assert any("is not in" in p for p in _problems(entry))


def test_rejects_unknown_series_file() -> None:
    entry = _authored()
    entry["series"] = "input/nope.json"
    assert any("not a known input series" in p for p in _problems(entry))


def test_rejects_unknown_status() -> None:
    entry = _authored()
    entry["status"] = "in_progress"
    assert any(".status:" in p for p in _problems(entry))


def test_rejects_bad_date() -> None:
    entry = _authored()
    entry["authored"]["date"] = "03-09-2026"
    assert any("YYYY-MM-DD" in p for p in _problems(entry))


def test_rejects_authored_entry_carrying_an_evaluation() -> None:
    entry = _authored()
    entry["evaluation"] = _evaluated()["evaluation"]
    assert any("must not carry an evaluation" in p for p in _problems(entry))


def test_rejects_evaluated_entry_without_an_evaluation() -> None:
    entry = _authored()
    entry["status"] = "evaluated_pass"
    assert any("required object for status" in p for p in _problems(entry))


def test_rejects_verdict_disagreeing_with_status() -> None:
    entry = _evaluated("pass")
    entry["evaluation"]["verdict"] = "fail"
    assert any("evaluation.verdict" in p for p in _problems(entry))


def test_rejects_evaluation_without_a_report_path() -> None:
    entry = _evaluated("pass")
    del entry["evaluation"]["report"]
    assert any("evaluation.report" in p for p in _problems(entry))


def test_rejects_author_grading_their_own_content() -> None:
    """CLAUDE.md constraint 5 — the maker never grades its own content."""
    entry = _evaluated("pass")
    entry["evaluation"]["by"] = entry["authored"]["by"]
    assert any("never grades its own content" in p for p in _problems(entry))


def test_rejects_bad_revision() -> None:
    entry = _authored()
    entry["revision"] = 0
    assert any(".revision:" in p for p in _problems(entry))


def test_rejects_duplicate_entries_for_one_subtemat() -> None:
    assert any("duplicate entry" in p for p in _problems(_authored(), _authored()))


def test_rejects_bad_json(tmp_path: Path) -> None:
    path = tmp_path / "register.json"
    path.write_text("{ not json", encoding="utf-8")
    with pytest.raises(SubtematRegisterError) as exc:
        load_register(path, series_paths=SERIES_PATHS)
    assert "invalid JSON" in str(exc.value)


# --- coverage join ---------------------------------------------------------------------------


def test_coverage_lists_every_curriculum_subtemat_once() -> None:
    entries = load_register(REGISTER, series_paths=SERIES_PATHS)
    rows = coverage(entries, SERIES_PATHS)
    index = curriculum_index(SERIES_PATHS)
    assert len(rows) == sum(len(pairs) for pairs in index.values())
    assert len({(r.series, r.temat, r.subtemat) for r in rows}) == len(rows)


def test_coverage_reports_unrecorded_subtematy_as_not_started() -> None:
    rows = coverage([], SERIES_PATHS)
    assert rows and all(r.status == "not_started" and r.entry is None for r in rows)


def test_coverage_reflects_a_recorded_entry(tmp_path: Path) -> None:
    series = json.loads((ROOT / "input" / "potegi_o_wykladniku_calkowitym.json").read_text("utf-8"))
    temat = series["tematy"][0]
    sub = temat["subtematy"][0]
    entry = {
        "series": "input/potegi_o_wykladniku_calkowitym.json",
        "temat": temat["nazwa"],
        "subtemat": sub["nazwa"],
        "stem": stem_for(temat["nazwa"], sub["nazwa"]),
        "status": "evaluated_pass",
        "authored": {"date": "2026-09-03", "by": "/author-subtemat session"},
        "evaluation": {
            "date": "2026-09-03",
            "by": "/evaluate session",
            "verdict": "pass",
            "report": "build/x.evaluation.md",
        },
    }
    path = tmp_path / "register.json"
    path.write_text(json.dumps({"entries": [entry]}), encoding="utf-8")
    entries = load_register(path, series_paths=SERIES_PATHS)
    rows = coverage(entries, SERIES_PATHS)
    matched = [r for r in rows if r.status == "evaluated_pass"]
    assert len(matched) == 1
    assert matched[0].entry is not None and matched[0].entry.verdict == "pass"


def test_lite_edition_stem_and_unknown_edition() -> None:
    assert stem_for("Potęgi", "Notacja wykładnicza", "lite") == "potegi/notacja-wykladnicza/lite/notacja-wykladnicza"
    with pytest.raises(ValueError):
        stem_for("Potęgi", "Notacja wykładnicza", "short")
