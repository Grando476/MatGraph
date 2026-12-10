"""Diagram-component request queue (the author→developer demand channel).

``state/diagram-requests.json`` is the persistent backlog of diagram components the library does
not have yet (docs/diagram-library.md). The **author** (``/author-subtemat``) appends an ``open``
request when a subtemat needs a shape that is not in ``vendor/matgraph/registry.json`` and stops;
a **Develop** session later builds the component (seed → register → golden) and closes the
request as ``done`` (pointing at the registry id it became) or ``rejected`` (with a reason).

This module keeps the queue honest: schema validation with path-tagged messages, unique ids,
and the cross-check that every ``done`` request names a component that really exists in the
registry — mirroring the input/answers gates.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

STATUSES = ("open", "done", "rejected")
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

# Free-text fields every request must fill so a Develop session can act on it without the
# author's session context.
_REQUIRED_TEXT_FIELDS = ("id", "date", "requested_by", "title", "needs", "example")


class DiagramRequestsError(Exception):
    """Raised when the diagram-requests queue is syntactically or structurally invalid."""

    def __init__(self, problems: list[str], *, path: str | None = None) -> None:
        self.problems = problems
        self.path = path
        location = f" ({path})" if path else ""
        detail = "\n".join(f"  - {p}" for p in problems)
        super().__init__(f"Invalid diagram-requests queue{location}:\n{detail}")


@dataclass(frozen=True)
class DiagramRequest:
    id: str
    date: str
    requested_by: str
    title: str
    needs: str
    example: str
    status: str
    suggested_params: str | None
    resolution: dict[str, Any] | None


def _is_nonempty_str(value: object) -> bool:
    return isinstance(value, str) and value.strip() != ""


def _validate_request(item: object, path: str, registry_ids: set[str]) -> list[str]:
    if not isinstance(item, dict):
        return [f"{path}: expected an object"]
    problems: list[str] = []
    for name in _REQUIRED_TEXT_FIELDS:
        if not _is_nonempty_str(item.get(name)):
            problems.append(f"{path}.{name}: expected a non-empty string")
    if _is_nonempty_str(item.get("date")) and not _DATE_RE.match(item["date"]):
        problems.append(f"{path}.date: expected YYYY-MM-DD, got {item['date']!r}")
    if "suggested_params" in item and not _is_nonempty_str(item["suggested_params"]):
        problems.append(f"{path}.suggested_params: expected a non-empty string when present")

    status = item.get("status")
    if status not in STATUSES:
        problems.append(f"{path}.status: expected one of {list(STATUSES)}, got {status!r}")
        return problems

    resolution = item.get("resolution")
    if status == "open":
        if resolution is not None:
            problems.append(f"{path}.resolution: an open request must not carry a resolution")
    elif not isinstance(resolution, dict):
        problems.append(f"{path}.resolution: required object for status {status!r}")
    elif status == "done":
        component = resolution.get("component")
        if not _is_nonempty_str(component):
            problems.append(f"{path}.resolution.component: expected the registry component id")
        elif component not in registry_ids:
            problems.append(
                f"{path}.resolution.component: {component!r} is not in the diagram registry "
                f"(known: {sorted(registry_ids)})"
            )
    elif status == "rejected" and not _is_nonempty_str(resolution.get("reason")):
        problems.append(f"{path}.resolution.reason: expected a non-empty string")
    return problems


def validate_requests(data: object, *, registry_ids: Iterable[str]) -> list[str]:
    """Structural validation of a parsed queue. Returns problems (empty == valid)."""
    if not isinstance(data, dict):
        return ["root: expected a JSON object"]
    requests = data.get("requests")
    if not isinstance(requests, list):
        return ["requests: expected an array (may be empty)"]
    ids = set(registry_ids)
    problems: list[str] = []
    seen: set[str] = set()
    for i, item in enumerate(requests):
        path = f"requests[{i}]"
        problems.extend(_validate_request(item, path, ids))
        req_id = item.get("id") if isinstance(item, dict) else None
        if isinstance(req_id, str):
            if req_id in seen:
                problems.append(f"{path}.id: duplicate request id {req_id!r}")
            seen.add(req_id)
    return problems


def _registry_component_ids(registry_path: Path) -> set[str]:
    registry: dict[str, Any] = json.loads(registry_path.read_text(encoding="utf-8"))
    return {str(c["id"]) for c in registry.get("components", []) if "id" in c}


def load_requests(
    path: str | Path, *, registry_path: str | Path
) -> list[DiagramRequest]:
    """Load and validate the queue against the diagram registry.

    Raises DiagramRequestsError with path-tagged messages on any problem.
    """
    path = Path(path)
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise DiagramRequestsError([f"cannot read file: {exc}"], path=str(path)) from exc
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise DiagramRequestsError(
            [f"invalid JSON: {exc.msg} (line {exc.lineno}, column {exc.colno})"],
            path=str(path),
        ) from exc

    problems = validate_requests(data, registry_ids=_registry_component_ids(Path(registry_path)))
    if problems:
        raise DiagramRequestsError(problems, path=str(path))

    return [
        DiagramRequest(
            id=r["id"],
            date=r["date"],
            requested_by=r["requested_by"],
            title=r["title"],
            needs=r["needs"],
            example=r["example"],
            status=r["status"],
            suggested_params=r.get("suggested_params"),
            resolution=r.get("resolution"),
        )
        for r in data["requests"]
    ]
