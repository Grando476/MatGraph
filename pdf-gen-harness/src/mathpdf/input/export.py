"""Reader for the app-database export format (one topic per file).

The curriculum database is the source of truth. Its export is one *topic* per file:
``{name, subtopics: [{name, importance, sort_order, task_groups: [{name, exercise}]}]}``. That maps
1:1 onto the series schema — topic → temat, subtopic → subtemat, task group → zadania category —
so the pipeline reads it natively by converting it to the series shape *before* validation. There
is no dział level: output paths are ``build/<temat>/<subtemat>``.

Exercises are multiple choice (``question`` / ``options`` / ``correct_index``); the question and
lettered options become the scope-hint ``content`` and the correct option the ``correct_answer``.
"""

from __future__ import annotations

from typing import Any

_LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def is_export(data: object) -> bool:
    """True if the parsed JSON looks like a database topic export rather than a series."""
    return isinstance(data, dict) and "subtopics" in data


def _clean(name: str) -> str:
    """Collapse runs of whitespace (source names contain double spaces); keep the wording."""
    return " ".join(name.split())


def _is_nonempty_str(value: object) -> bool:
    return isinstance(value, str) and value.strip() != ""


def _convert_exercise(exercise: object, path: str) -> tuple[dict[str, str] | None, list[str]]:
    if not isinstance(exercise, dict):
        return None, [f"{path}: expected an object"]
    content = exercise.get("content")
    if not isinstance(content, dict):
        return None, [f"{path}.content: expected an object"]
    problems: list[str] = []
    question, options, index = content.get("question"), content.get("options"), content.get("correct_index")
    if not _is_nonempty_str(question):
        problems.append(f"{path}.content.question: expected a non-empty string")
    if not isinstance(options, list) or not options or not all(_is_nonempty_str(o) for o in options):
        problems.append(f"{path}.content.options: expected a non-empty array of non-empty strings")
    elif not isinstance(index, int) or isinstance(index, bool) or not 0 <= index < len(options):
        problems.append(f"{path}.content.correct_index: expected an index into options, got {index!r}")
    if not _is_nonempty_str(exercise.get("id")):
        problems.append(f"{path}.id: expected a non-empty string")
    if problems:
        return None, problems
    assert isinstance(options, list) and isinstance(index, int)
    lettered = "  ".join(f"({_LETTERS[i % 26]}) {o}" for i, o in enumerate(options))
    return {
        "id": exercise["id"],
        "content": f"{question}  {lettered}",
        "correct_answer": options[index],
    }, []


def convert_export(data: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    """Convert an export into the series shape. Returns (series_dict, problems)."""
    problems: list[str] = []
    if not _is_nonempty_str(data.get("name")):
        problems.append("name: expected a non-empty string (the temat name)")
    subtopics = data.get("subtopics")
    subtematy: list[dict[str, Any]] = []
    if not isinstance(subtopics, list) or not subtopics:
        problems.append("subtopics: expected a non-empty array")
        subtopics = []
    for i, sub in enumerate(subtopics):
        if not isinstance(sub, dict):
            problems.append(f"subtopics[{i}]: expected an object")

    def _order(item: tuple[int, Any]) -> int:
        order = item[1].get("sort_order")
        return order if isinstance(order, int) else 0

    for i, sub in sorted(((i, s) for i, s in enumerate(subtopics) if isinstance(s, dict)), key=_order):
        spath = f"subtopics[{i}]"
        if not _is_nonempty_str(sub.get("name")):
            problems.append(f"{spath}.name: expected a non-empty string")
            continue
        zadania: dict[str, list[dict[str, str]]] = {}
        groups = sub.get("task_groups")
        if not isinstance(groups, list):
            problems.append(f"{spath}.task_groups: expected an array")
            groups = []
        for j, group in enumerate(groups):
            gpath = f"{spath}.task_groups[{j}]"
            if not isinstance(group, dict) or not _is_nonempty_str(group.get("name")):
                problems.append(f"{gpath}.name: expected a non-empty string")
                continue
            items: list[dict[str, str]] = []
            if group.get("exercise") is not None:
                converted, errs = _convert_exercise(group["exercise"], f"{gpath}.exercise")
                problems.extend(errs)
                if converted:
                    items.append(converted)
            zadania[_clean(group["name"])] = items
        entry: dict[str, Any] = {"nazwa": _clean(sub["name"]), "zadania": zadania}
        if isinstance(sub.get("importance"), int):
            entry["waznosc"] = sub["importance"]
        subtematy.append(entry)
    name = data.get("name")
    temat = {"nazwa": _clean(name) if isinstance(name, str) else "", "subtematy": subtematy}
    return {"tematy": [temat]}, problems
