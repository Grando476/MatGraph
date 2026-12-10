"""Tier 1 (engineering) tests for input-series validation.

Covers both directions: valid input is accepted and typed; malformed input is rejected with
clear errors. See docs/testing-strategy.md and docs/requirements.md §2.
"""

import json
from pathlib import Path

import pytest

from mathpdf.input import SeriesValidationError, load_series, validate_series
from mathpdf.input.validate import _build_series as load_series_from_dict

pytestmark = pytest.mark.engineering

ROOT = Path(__file__).resolve().parents[2]
SAMPLE = ROOT / "input" / "potegi_o_wykladniku_calkowitym.json"


def _valid_min() -> dict[str, object]:
    return {
        "dzial": "Potęgi i pierwiastki",
        "tematy": [
            {
                "nazwa": "Potęgi",
                "subtematy": [
                    {
                        "nazwa": "Definicja potęgi",
                        "zadania": {
                            "Liczenie potęg": [
                                {"id": "1", "content": "Oblicz $2^5$", "correct_answer": "32"}
                            ],
                            "Kategoria pusta": [],
                        },
                    }
                ],
            }
        ],
    }


# --- accept valid ---------------------------------------------------------------------------


def test_valid_minimal_series_has_no_problems() -> None:
    assert validate_series(_valid_min()) == []


def test_sample_series_loads_and_is_typed() -> None:
    series = load_series(SAMPLE)
    assert series.dzial == "Potęgi i pierwiastki"
    assert series.subtemat_count == 4
    # exercises are parsed into the typed model
    first = series.tematy[0].subtematy[0]
    assert first.zadania  # has at least one category
    some_exercise = next(z for items in first.zadania.values() if items for z in items)
    assert some_exercise.id and some_exercise.correct_answer


def test_empty_category_is_allowed() -> None:
    data = _valid_min()
    # the sample already has empty categories; confirm they don't trip validation
    assert validate_series(data) == []


# --- reject malformed -----------------------------------------------------------------------


def test_root_must_be_object() -> None:
    assert validate_series([1, 2, 3]) == ["root: expected a JSON object"]


def test_missing_dzial_is_accepted() -> None:
    data = _valid_min()
    del data["dzial"]
    assert validate_series(data) == []
    assert load_series_from_dict(data).dzial is None


def test_tematy_must_be_nonempty_array() -> None:
    data = _valid_min()
    data["tematy"] = []
    assert any("tematy" in p for p in validate_series(data))


def test_bad_zadania_shape_is_reported() -> None:
    data = _valid_min()
    data["tematy"][0]["subtematy"][0]["zadania"] = "not-an-object"  # type: ignore[index]
    problems = validate_series(data)
    assert any("zadania" in p for p in problems)


def test_exercise_missing_field_is_reported() -> None:
    data = _valid_min()
    zadania = data["tematy"][0]["subtematy"][0]["zadania"]  # type: ignore[index]
    zadania["Liczenie potęg"][0] = {"id": "1", "content": "Oblicz $2^5$"}  # no correct_answer
    problems = validate_series(data)
    assert any("correct_answer" in p for p in problems)


# --- load_series raises on syntax + schema errors -------------------------------------------


def test_load_series_raises_on_invalid_json(tmp_path: Path) -> None:
    bad = tmp_path / "bad.json"
    bad.write_text('{"dzial": "x", ', encoding="utf-8")  # truncated
    with pytest.raises(SeriesValidationError) as exc:
        load_series(bad)
    assert any("invalid JSON" in p for p in exc.value.problems)


def test_load_series_raises_on_schema_error(tmp_path: Path) -> None:
    f = tmp_path / "schema.json"
    f.write_text(json.dumps({"dzial": "x", "tematy": []}), encoding="utf-8")
    with pytest.raises(SeriesValidationError) as exc:
        load_series(f)
    assert exc.value.problems  # non-empty problem list


# --- database topic export (one temat per file; no dział) ------------------------------------

EXPORT = ROOT / "input" / "liczby_naturalne_i_calkowite.json"


def _export_min() -> dict[str, object]:
    return {
        "name": "Liczby",
        "subtopics": [
            {
                "name": "Dwa  spacje.",
                "importance": 4,
                "sort_order": 1,
                "task_groups": [
                    {
                        "name": "Grupa",
                        "exercise": {
                            "id": "e1",
                            "content": {"question": "Ile to $1+1$?", "options": ["1", "2"], "correct_index": 1},
                        },
                    },
                    {"name": "Bez zadania", "exercise": None},
                ],
            },
            {"name": "Pierwszy", "sort_order": 0, "task_groups": []},
        ],
    }


def test_export_is_read_natively_as_one_temat() -> None:
    data = _export_min()
    assert validate_series(data) == []
    series = load_series_from_dict(data)
    assert series.dzial is None and len(series.tematy) == 1
    assert series.tematy[0].nazwa == "Liczby"
    # ordered by sort_order, whitespace collapsed, importance carried as waznosc
    assert [s.nazwa for s in series.tematy[0].subtematy] == ["Pierwszy", "Dwa spacje."]
    sub = series.tematy[0].subtematy[1]
    assert sub.waznosc == 4
    assert sub.zadania["Grupa"][0].correct_answer == "2"
    assert "(B) 2" in sub.zadania["Grupa"][0].content
    assert sub.zadania["Bez zadania"] == []


def test_export_bad_correct_index_is_reported() -> None:
    data = _export_min()
    data["subtopics"][0]["task_groups"][0]["exercise"]["content"]["correct_index"] = 5  # type: ignore[index]
    problems = validate_series(data)
    assert any("correct_index" in p for p in problems)


def test_export_without_name_or_subtopics_is_reported() -> None:
    problems = validate_series({"subtopics": []})
    assert any(p.startswith("name") for p in problems)
    assert any(p.startswith("subtopics") for p in problems)


def test_real_export_loads() -> None:
    series = load_series(EXPORT)
    assert [t.nazwa for t in series.tematy] == ["Liczby Naturalne i Całkowite"]
    assert series.subtemat_count == 3
