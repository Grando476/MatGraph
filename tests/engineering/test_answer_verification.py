"""Tier 1 (engineering) tests for the SymPy answer-verifier machinery.

Covers both layers of qa.verify_answers: the sidecar schema gate (valid accepted + typed,
malformed rejected with path-tagged errors) and the per-kind re-derivation (each answer_check
kind passes on a true answer and fails on a wrong one, without ever crashing). The canonical
fixture itself is gated in tests/content (Tier 2). See docs/authoring-workflow.md.
"""

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

from mathpdf.qa import AnswersValidationError, load_answers, validate_answers
from mathpdf.qa.verify_answers import AnswerCheck, ExerciseAnswer, verify_exercise

pytestmark = pytest.mark.engineering

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "samples" / "answers" / "sample.answers.json"


def _valid_min() -> dict[str, Any]:
    return {
        "subtemat": "Notacja wykładnicza",
        "track": "podstawowa",
        "exercises": [
            {
                "id": "ex1",
                "statement": "Oblicz 2^3 · 2^5.",
                "final_answer_tex": "$2^{8}$",
                "answer_check": {"kind": "sympy_equiv", "expr": "2**3 * 2**5", "expected": "2**8"},
            }
        ],
    }


def _verify(kind: str, fields: dict[str, Any]) -> Any:
    exercise = ExerciseAnswer("ex", "statement", "$x$", AnswerCheck(kind, fields))
    return verify_exercise(exercise)


# --- schema: accept valid ---------------------------------------------------------------------


def test_valid_minimal_sidecar_has_no_problems() -> None:
    assert validate_answers(_valid_min()) == []


def test_canonical_fixture_loads_and_is_typed() -> None:
    sidecar = load_answers(FIXTURE)
    assert sidecar.track == "podstawowa"
    kinds = {ex.check.kind for ex in sidecar.exercises}
    # the fixture exercises every contract kind (docs/authoring-workflow.md)
    assert kinds == {"sympy_equiv", "numeric", "set_equiv", "equation_solutions", "unverifiable"}


# --- schema: reject malformed -----------------------------------------------------------------


def test_root_must_be_object() -> None:
    assert validate_answers([1, 2]) == ["root: expected a JSON object"]


def test_unknown_track_is_reported() -> None:
    data = _valid_min()
    data["track"] = "zawodowa"
    assert any("track" in p for p in validate_answers(data))


def test_exercises_must_be_nonempty() -> None:
    data = _valid_min()
    data["exercises"] = []
    assert any("exercises" in p for p in validate_answers(data))


def test_unknown_check_kind_is_reported() -> None:
    data = _valid_min()
    data["exercises"][0]["answer_check"]["kind"] = "guess"
    problems = validate_answers(data)
    assert any("answer_check.kind" in p for p in problems)


def test_missing_kind_field_is_reported() -> None:
    data = _valid_min()
    del data["exercises"][0]["answer_check"]["expected"]
    problems = validate_answers(data)
    assert any("expected" in p for p in problems)


def test_numeric_requires_value_and_sane_tol() -> None:
    data = _valid_min()
    data["exercises"][0]["answer_check"] = {"kind": "numeric", "expr": "2**8", "tol": -1}
    problems = validate_answers(data)
    assert any(".value" in p for p in problems)
    assert any(".tol" in p for p in problems)


def test_duplicate_exercise_ids_are_reported() -> None:
    data = _valid_min()
    data["exercises"].append(json.loads(json.dumps(data["exercises"][0])))
    assert any("duplicate" in p for p in validate_answers(data))


def test_load_answers_raises_on_invalid_json(tmp_path: Path) -> None:
    bad = tmp_path / "bad.answers.json"
    bad.write_text('{"subtemat": ', encoding="utf-8")
    with pytest.raises(AnswersValidationError) as exc:
        load_answers(bad)
    assert any("invalid JSON" in p for p in exc.value.problems)


# --- verification: each kind passes on true answers -------------------------------------------


def test_sympy_equiv_passes_on_equivalent_forms() -> None:
    result = _verify("sympy_equiv", {"expr": "(x+1)**2", "expected": "x**2 + 2*x + 1"})
    assert result.status == "verified"


def test_numeric_passes_within_tolerance() -> None:
    assert _verify("numeric", {"expr": "Rational(3,4) + Rational(1,4)", "value": 1}).status == (
        "verified"
    )
    assert _verify("numeric", {"expr": "sqrt(2)", "value": 1.4142, "tol": 0.001}).status == (
        "verified"
    )


def test_set_equiv_passes_on_reordered_union() -> None:
    result = _verify(
        "set_equiv",
        {
            "expr": "Union(Interval(-oo, -2), Interval(3, oo))",
            "expected": "Union(Interval(3, oo), Interval(-oo, -2))",
        },
    )
    assert result.status == "verified"


def test_equation_solutions_passes_and_respects_real_domain() -> None:
    ok = _verify(
        "equation_solutions", {"equation": "x**2 - 5*x + 6", "var": "x", "expected": "{2, 3}"}
    )
    assert ok.status == "verified"
    # no real roots -> EmptySet over the default (real) domain
    none_real = _verify(
        "equation_solutions", {"equation": "x**2 + 1", "var": "x", "expected": "EmptySet"}
    )
    assert none_real.status == "verified"


# --- verification: wrong answers fail, errors never crash -------------------------------------


def test_sympy_equiv_fails_on_wrong_answer() -> None:
    assert _verify("sympy_equiv", {"expr": "2**8", "expected": "2**9"}).status == "failed"


def test_numeric_fails_outside_tolerance_and_on_free_symbols() -> None:
    assert _verify("numeric", {"expr": "sqrt(2)", "value": 1.5, "tol": 0.01}).status == "failed"
    assert _verify("numeric", {"expr": "x + 1", "value": 1}).status == "failed"


def test_set_equiv_fails_on_different_sets() -> None:
    result = _verify(
        "set_equiv", {"expr": "Interval(0, 1)", "expected": "Interval(0, 2)"}
    )
    assert result.status == "failed"


def test_equation_solutions_fails_on_wrong_set() -> None:
    result = _verify(
        "equation_solutions", {"equation": "x**2 - 5*x + 6", "var": "x", "expected": "{2, 4}"}
    )
    assert result.status == "failed"


def test_unparseable_expression_fails_without_crashing() -> None:
    result = _verify("sympy_equiv", {"expr": "2 +* 3", "expected": "5"})
    assert result.status == "failed"
    assert "verifier error" in result.detail


def test_unverifiable_is_surfaced_never_verified() -> None:
    result = _verify("unverifiable", {"reason": "dowód — ocena człowieka"})
    assert result.status == "unverifiable"
    assert "dowód" in result.detail


# --- runner: exit codes gate the pipeline -----------------------------------------------------


def _run_runner(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "verify_answers.py"), *args],
        capture_output=True,
        text=True,
        check=False,
    )


def test_runner_exits_zero_on_canonical_fixture() -> None:
    result = _run_runner(str(FIXTURE))
    assert result.returncode == 0, result.stdout + result.stderr
    assert "OVERALL: PASS" in result.stdout


def test_runner_exits_nonzero_on_failing_sidecar(tmp_path: Path) -> None:
    data = _valid_min()
    data["exercises"][0]["answer_check"]["expected"] = "2**9"  # wrong on purpose
    bad = tmp_path / "wrong.answers.json"
    bad.write_text(json.dumps(data), encoding="utf-8")
    result = _run_runner(str(bad))
    assert result.returncode == 1
    assert "OVERALL: FAIL" in result.stdout
