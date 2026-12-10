"""Input-series validation (Tier 1 — engineering gate).

Accepts the series schema or a database topic export (see ``export.py``).

Two layers:
  - syntax: the file is valid JSON (via `load_series`);
  - schema: the structure matches the expected shape (via `validate_series`).

Malformed input fails fast with clear, path-tagged messages — never silently. See
docs/requirements.md §2 (the sample was shipped with a JSON error, which motivated this gate).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, cast

from mathpdf.input.export import convert_export, is_export
from mathpdf.input.model import Series, Subtemat, Temat, Zadanie


class SeriesValidationError(Exception):
    """Raised when an input series is syntactically or structurally invalid."""

    def __init__(self, problems: list[str], *, path: str | None = None) -> None:
        self.problems = problems
        self.path = path
        location = f" ({path})" if path else ""
        detail = "\n".join(f"  - {p}" for p in problems)
        super().__init__(f"Invalid input series{location}:\n{detail}")


def _is_nonempty_str(value: object) -> bool:
    return isinstance(value, str) and value.strip() != ""


def _validate_zadanie(item: object, path: str) -> list[str]:
    if not isinstance(item, dict):
        return [f"{path}: expected an object"]
    problems: list[str] = []
    for field in ("id", "content", "correct_answer"):
        if not _is_nonempty_str(item.get(field)):
            problems.append(f"{path}.{field}: expected a non-empty string")
    return problems


def _validate_subtemat(sub: object, path: str) -> list[str]:
    if not isinstance(sub, dict):
        return [f"{path}: expected an object"]
    problems: list[str] = []
    if not _is_nonempty_str(sub.get("nazwa")):
        problems.append(f"{path}.nazwa: expected a non-empty string")
    zadania = sub.get("zadania")
    if not isinstance(zadania, dict):
        problems.append(f"{path}.zadania: expected an object mapping category -> exercises")
    else:
        for category, items in zadania.items():
            cpath = f"{path}.zadania[{category!r}]"
            if not isinstance(items, list):
                problems.append(f"{cpath}: expected an array of exercises")
                continue
            for i, item in enumerate(items):
                problems.extend(_validate_zadanie(item, f"{cpath}[{i}]"))
    return problems


def _validate_temat(temat: object, path: str) -> list[str]:
    if not isinstance(temat, dict):
        return [f"{path}: expected an object"]
    problems: list[str] = []
    if not _is_nonempty_str(temat.get("nazwa")):
        problems.append(f"{path}.nazwa: expected a non-empty string")
    subtematy = temat.get("subtematy")
    if not isinstance(subtematy, list) or not subtematy:
        problems.append(f"{path}.subtematy: expected a non-empty array")
    else:
        for i, sub in enumerate(subtematy):
            problems.extend(_validate_subtemat(sub, f"{path}.subtematy[{i}]"))
    return problems


def validate_series(data: object) -> list[str]:
    """Structural validation of a parsed series. Returns problems (empty == valid)."""
    if not isinstance(data, dict):
        return ["root: expected a JSON object"]
    if is_export(data):
        converted, export_problems = convert_export(data)
        return export_problems or validate_series(converted)
    problems: list[str] = []
    if "dzial" in data and not _is_nonempty_str(data["dzial"]):
        problems.append("dzial: if present, expected a non-empty string")
    tematy = data.get("tematy")
    if not isinstance(tematy, list) or not tematy:
        problems.append("tematy: expected a non-empty array")
    else:
        for i, temat in enumerate(tematy):
            problems.extend(_validate_temat(temat, f"tematy[{i}]"))
    return problems


def _build_series(data: object) -> Series:
    """Build the typed model from data already known to be valid."""
    root = cast(dict[str, Any], data)
    if is_export(root):
        root, _ = convert_export(root)
    tematy = [
        Temat(
            nazwa=t["nazwa"],
            subtematy=[
                Subtemat(
                    nazwa=s["nazwa"],
                    zadania={
                        category: [
                            Zadanie(
                                id=z["id"],
                                content=z["content"],
                                correct_answer=z["correct_answer"],
                            )
                            for z in items
                        ]
                        for category, items in s["zadania"].items()
                    },
                    waznosc=s["waznosc"] if isinstance(s.get("waznosc"), int) else None,
                    kolor=s["kolor"] if isinstance(s.get("kolor"), str) else None,
                )
                for s in t["subtematy"]
            ],
        )
        for t in root["tematy"]
    ]
    return Series(tematy=tematy, dzial=root.get("dzial"))


def load_series(path: str | Path) -> Series:
    """Load, validate (syntax + schema), and return a typed Series.

    Raises SeriesValidationError with clear messages on any syntax or schema problem.
    """
    path = Path(path)
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise SeriesValidationError([f"cannot read file: {exc}"], path=str(path)) from exc

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise SeriesValidationError(
            [f"invalid JSON: {exc.msg} (line {exc.lineno}, column {exc.colno})"],
            path=str(path),
        ) from exc

    problems = validate_series(data)
    if problems:
        raise SeriesValidationError(problems, path=str(path))
    return _build_series(data)
