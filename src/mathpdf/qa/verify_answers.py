"""Answer verification (Tier 2 — content QA): re-derive the answers sidecar with SymPy.

Every authored subtemat ships a machine-checkable sidecar (``<subtemat>.answers.json``, contract
in docs/authoring-workflow.md) whose ``answer_check`` entries this module re-derives independently:

    sympy_equiv         simplify(expr - expected) == 0 (with ``.equals`` fallback)
    numeric             |N(expr) - value| <= tol   (tol defaults to 0)
    set_equiv           expr and expected are equal SymPy sets (Interval/Union/FiniteSet)
    equation_solutions  solveset(equation, var, domain) equals the expected solution set
    unverifiable        NOT machine-checked — surfaced for the human, never counted as verified

Two layers, mirroring the input gate (mathpdf.input.validate):
  - schema: the sidecar matches the contract (``load_answers`` raises ``AnswersValidationError``
    with path-tagged messages);
  - verification: each check is re-derived (``verify_sidecar`` / ``verify_answers_file``).

Expressions are SymPy syntax (``**``, ``sqrt(...)``, ``Rational(1,2)``, ``oo``,
``Interval(a, b)``); ``{2, 3}`` is accepted as shorthand for ``FiniteSet(2, 3)``.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

import sympy
from sympy.parsing.sympy_parser import parse_expr

TRACKS = ("podstawowa", "rozszerzona")
DOMAINS: dict[str, Any] = {"reals": sympy.S.Reals, "complex": sympy.S.Complexes}

CheckStatus = Literal["verified", "failed", "unverifiable"]


class AnswersValidationError(Exception):
    """Raised when an answers sidecar is syntactically or structurally invalid."""

    def __init__(self, problems: list[str], *, path: str | None = None) -> None:
        self.problems = problems
        self.path = path
        location = f" ({path})" if path else ""
        detail = "\n".join(f"  - {p}" for p in problems)
        super().__init__(f"Invalid answers sidecar{location}:\n{detail}")


@dataclass(frozen=True)
class AnswerCheck:
    kind: str
    fields: Mapping[str, Any]


@dataclass(frozen=True)
class ExerciseAnswer:
    id: str
    statement: str
    final_answer_tex: str
    check: AnswerCheck


@dataclass(frozen=True)
class AnswersSidecar:
    subtemat: str
    track: str
    exercises: list[ExerciseAnswer]


@dataclass(frozen=True)
class VerifyResult:
    exercise_id: str
    kind: str
    status: CheckStatus
    detail: str


# ---- schema layer ----------------------------------------------------------

_KIND_STR_FIELDS: dict[str, tuple[str, ...]] = {
    "sympy_equiv": ("expr", "expected"),
    "numeric": ("expr",),
    "set_equiv": ("expr", "expected"),
    "equation_solutions": ("equation", "var", "expected"),
    "unverifiable": ("reason",),
}


def _is_nonempty_str(value: object) -> bool:
    return isinstance(value, str) and value.strip() != ""


def _validate_check(check: object, path: str) -> list[str]:
    if not isinstance(check, dict):
        return [f"{path}: expected an object"]
    problems: list[str] = []
    kind = check.get("kind")
    if kind not in _KIND_STR_FIELDS:
        return [f"{path}.kind: expected one of {sorted(_KIND_STR_FIELDS)}, got {kind!r}"]
    for name in _KIND_STR_FIELDS[kind]:
        if not _is_nonempty_str(check.get(name)):
            problems.append(f"{path}.{name}: expected a non-empty string ({kind})")
    if kind == "numeric":
        value = check.get("value")
        if not (isinstance(value, (int, float)) and not isinstance(value, bool)) and not (
            _is_nonempty_str(value)
        ):
            problems.append(f"{path}.value: expected a number or expression string")
        tol = check.get("tol", 0)
        if not (isinstance(tol, (int, float)) and not isinstance(tol, bool)) or tol < 0:
            problems.append(f"{path}.tol: expected a number >= 0")
    if kind == "equation_solutions":
        domain = check.get("domain", "reals")
        if domain not in DOMAINS:
            problems.append(f"{path}.domain: expected one of {sorted(DOMAINS)}, got {domain!r}")
    return problems


def _validate_exercise(item: object, path: str) -> list[str]:
    if not isinstance(item, dict):
        return [f"{path}: expected an object"]
    problems: list[str] = []
    for name in ("id", "statement", "final_answer_tex"):
        if not _is_nonempty_str(item.get(name)):
            problems.append(f"{path}.{name}: expected a non-empty string")
    problems.extend(_validate_check(item.get("answer_check"), f"{path}.answer_check"))
    return problems


def validate_answers(data: object) -> list[str]:
    """Structural validation of a parsed sidecar. Returns problems (empty == valid)."""
    if not isinstance(data, dict):
        return ["root: expected a JSON object"]
    problems: list[str] = []
    if not _is_nonempty_str(data.get("subtemat")):
        problems.append("subtemat: expected a non-empty string")
    if data.get("track") not in TRACKS:
        problems.append(f"track: expected one of {list(TRACKS)}, got {data.get('track')!r}")
    exercises = data.get("exercises")
    if not isinstance(exercises, list) or not exercises:
        problems.append("exercises: expected a non-empty array")
    else:
        seen: set[str] = set()
        for i, item in enumerate(exercises):
            path = f"exercises[{i}]"
            problems.extend(_validate_exercise(item, path))
            ex_id = item.get("id") if isinstance(item, dict) else None
            if isinstance(ex_id, str):
                if ex_id in seen:
                    problems.append(f"{path}.id: duplicate exercise id {ex_id!r}")
                seen.add(ex_id)
    return problems


def _build_sidecar(data: Mapping[str, Any]) -> AnswersSidecar:
    """Build the typed model from data already known to be valid."""
    exercises = [
        ExerciseAnswer(
            id=ex["id"],
            statement=ex["statement"],
            final_answer_tex=ex["final_answer_tex"],
            check=AnswerCheck(
                kind=ex["answer_check"]["kind"],
                fields={k: v for k, v in ex["answer_check"].items() if k != "kind"},
            ),
        )
        for ex in data["exercises"]
    ]
    return AnswersSidecar(subtemat=data["subtemat"], track=data["track"], exercises=exercises)


def load_answers(path: str | Path) -> AnswersSidecar:
    """Load and validate (syntax + schema) an answers sidecar into the typed model.

    Raises AnswersValidationError with path-tagged messages on any problem.
    """
    path = Path(path)
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise AnswersValidationError([f"cannot read file: {exc}"], path=str(path)) from exc
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise AnswersValidationError(
            [f"invalid JSON: {exc.msg} (line {exc.lineno}, column {exc.colno})"],
            path=str(path),
        ) from exc
    problems = validate_answers(data)
    if problems:
        raise AnswersValidationError(problems, path=str(path))
    return _build_sidecar(data)


# ---- verification layer ----------------------------------------------------


def _parse(text: str) -> Any:
    """Parse a SymPy-syntax expression; brace/list literals become FiniteSet."""
    obj = parse_expr(text.strip())
    if isinstance(obj, (set, frozenset, list, tuple)):
        return sympy.FiniteSet(*obj)
    return obj


def _sets_equal(a: Any, b: Any) -> bool:
    if a == b:
        return True
    difference = a.symmetric_difference(b)
    return bool(difference == sympy.S.EmptySet or difference.is_empty is True)


def _check_sympy_equiv(fields: Mapping[str, Any]) -> tuple[bool, str]:
    expr, expected = _parse(fields["expr"]), _parse(fields["expected"])
    difference = sympy.simplify(expr - expected)
    if difference == 0 or expr.equals(expected) is True:
        return True, f"{fields['expr']} == {fields['expected']} (symbolic)"
    return False, f"not equivalent: ({expr}) - ({expected}) simplifies to {difference}"


def _check_numeric(fields: Mapping[str, Any]) -> tuple[bool, str]:
    expr = _parse(fields["expr"])
    value = fields["value"]
    expected = _parse(value) if isinstance(value, str) else _parse(repr(value))
    tol = fields.get("tol", 0)
    difference = sympy.N(sympy.Abs(expr - expected), 30)
    if difference.free_symbols:
        return False, f"expression is not numeric (free symbols: {difference.free_symbols})"
    if bool(difference <= tol):
        return True, f"{fields['expr']} = {expected} (within tol={tol})"
    return False, f"|{fields['expr']} - {expected}| = {difference} > tol={tol}"


def _check_set_equiv(fields: Mapping[str, Any]) -> tuple[bool, str]:
    got, expected = _parse(fields["expr"]), _parse(fields["expected"])
    for obj, name in ((got, "expr"), (expected, "expected")):
        if not isinstance(obj, sympy.Set):
            return False, f"{name} is not a SymPy set: {obj}"
    if _sets_equal(got, expected):
        return True, f"{got} == {expected} (as sets)"
    return False, f"sets differ: {got} vs {expected}"


def _parse_equation(text: str) -> Any:
    """Parse an equation/inequality: ``Eq(...)``, relational, ``lhs = rhs``, or expr (== 0)."""
    stripped = text.strip()
    if "Eq(" in stripped or any(op in stripped for op in ("<", ">", "==", "!=")):
        return _parse(stripped)
    if "=" in stripped:
        lhs, _, rhs = stripped.partition("=")
        return sympy.Eq(_parse(lhs), _parse(rhs))
    return sympy.Eq(_parse(stripped), 0)


def _check_equation_solutions(fields: Mapping[str, Any]) -> tuple[bool, str]:
    equation = _parse_equation(fields["equation"])
    var = sympy.Symbol(str(fields["var"]).strip())
    domain = DOMAINS[fields.get("domain", "reals")]
    solutions = sympy.solveset(equation, var, domain=domain)
    expected = _parse(fields["expected"])
    if not isinstance(expected, sympy.Set):
        expected = sympy.FiniteSet(expected)
    if _sets_equal(solutions, expected):
        return True, f"solveset({fields['equation']}, {var}) == {expected}"
    return False, f"solveset({fields['equation']}, {var}) = {solutions}, expected {expected}"


_KIND_VERIFIERS: dict[str, Callable[[Mapping[str, Any]], tuple[bool, str]]] = {
    "sympy_equiv": _check_sympy_equiv,
    "numeric": _check_numeric,
    "set_equiv": _check_set_equiv,
    "equation_solutions": _check_equation_solutions,
}


def verify_exercise(exercise: ExerciseAnswer) -> VerifyResult:
    """Re-derive one exercise's answer_check. Never raises: verifier errors are failures."""
    check = exercise.check
    if check.kind == "unverifiable":
        return VerifyResult(
            exercise.id, check.kind, "unverifiable", str(check.fields["reason"])
        )
    try:
        passed, detail = _KIND_VERIFIERS[check.kind](check.fields)
    except Exception as exc:  # sympy parse/derivation errors -> a failed check, not a crash
        return VerifyResult(
            exercise.id, check.kind, "failed", f"verifier error: {type(exc).__name__}: {exc}"
        )
    return VerifyResult(exercise.id, check.kind, "verified" if passed else "failed", detail)


def verify_sidecar(sidecar: AnswersSidecar) -> list[VerifyResult]:
    """Re-derive every exercise's answer_check in a validated sidecar."""
    return [verify_exercise(ex) for ex in sidecar.exercises]


# ---- report ----------------------------------------------------------------


@dataclass
class AnswersReport:
    sidecar_path: Path
    results: list[VerifyResult] = field(default_factory=list)
    schema_problems: list[str] = field(default_factory=list)
    subtemat: str | None = None
    track: str | None = None

    @property
    def passed(self) -> bool:
        """True iff schema-valid and no check failed. `unverifiable` does not fail the gate —
        it is surfaced (WARN) for the human and excluded from the verified count."""
        return not self.schema_problems and all(r.status != "failed" for r in self.results)

    def counts(self) -> dict[CheckStatus, int]:
        counts: dict[CheckStatus, int] = {"verified": 0, "failed": 0, "unverifiable": 0}
        for r in self.results:
            counts[r.status] += 1
        return counts

    def render(self) -> str:
        lines = [f"Answer-verification report for {self.sidecar_path}"]
        if self.subtemat is not None:
            lines.append(f"  subtemat: {self.subtemat} ({self.track})")
        for p in self.schema_problems:
            lines.append(f"  [FAIL] schema: {p}")
        status_tag = {"verified": "PASS", "failed": "FAIL", "unverifiable": "WARN"}
        for r in self.results:
            lines.append(f"  [{status_tag[r.status]}] {r.exercise_id} ({r.kind}): {r.detail}")
        c = self.counts()
        lines.append("")
        lines.append(
            f"OVERALL: {'PASS' if self.passed else 'FAIL'} "
            f"({c['verified']} verified, {c['failed']} failed, {c['unverifiable']} unverifiable)"
        )
        return "\n".join(lines)


def verify_answers_file(path: str | Path) -> AnswersReport:
    """Load, schema-validate, and re-derive one sidecar file into an AnswersReport."""
    path = Path(path)
    try:
        sidecar = load_answers(path)
    except AnswersValidationError as exc:
        return AnswersReport(sidecar_path=path, schema_problems=exc.problems)
    return AnswersReport(
        sidecar_path=path,
        results=verify_sidecar(sidecar),
        subtemat=sidecar.subtemat,
        track=sidecar.track,
    )
