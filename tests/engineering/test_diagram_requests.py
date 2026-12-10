"""Tier 1 (engineering) tests for the diagram-component request queue.

The queue (state/diagram-requests.json) is the persistent author→developer demand channel
(docs/diagram-library.md): requests must stay actionable (all fields present) and closed ones
must stay true (a 'done' request points at a component that really exists in the registry).
"""

import json
from pathlib import Path
from typing import Any

import pytest

from mathpdf.qa.diagram_requests import (
    DiagramRequestsError,
    load_requests,
    validate_requests,
)

pytestmark = pytest.mark.engineering

ROOT = Path(__file__).resolve().parents[2]
QUEUE = ROOT / "state" / "diagram-requests.json"
REGISTRY = ROOT / "vendor" / "matgraph" / "registry.json"

REGISTRY_IDS = {"number-line", "parabola"}


def _valid_open() -> dict[str, Any]:
    return {
        "id": "req-001",
        "date": "2026-07-12",
        "requested_by": "build/temat/subtemat",
        "title": "Right triangle with labeled sides",
        "needs": "Triangle with right-angle mark and side labels a, b, c.",
        "example": "a=3, b=4, c=5.",
        "status": "open",
    }


def _queue(*requests: dict[str, Any]) -> dict[str, Any]:
    return {"requests": list(requests)}


# --- the checked-in queue is valid ------------------------------------------------------------


def test_checked_in_queue_loads_against_real_registry() -> None:
    requests = load_requests(QUEUE, registry_path=REGISTRY)
    assert all(r.status in ("open", "done", "rejected") for r in requests)


def test_empty_queue_is_valid() -> None:
    assert validate_requests({"requests": []}, registry_ids=REGISTRY_IDS) == []


def test_valid_open_request_has_no_problems() -> None:
    assert validate_requests(_queue(_valid_open()), registry_ids=REGISTRY_IDS) == []


def test_done_request_pointing_at_registered_component_is_valid() -> None:
    done = _valid_open() | {"status": "done", "resolution": {"component": "parabola"}}
    assert validate_requests(_queue(done), registry_ids=REGISTRY_IDS) == []


# --- reject malformed / untrue queues ---------------------------------------------------------


def test_missing_actionable_field_is_reported() -> None:
    request = _valid_open()
    del request["needs"]
    problems = validate_requests(_queue(request), registry_ids=REGISTRY_IDS)
    assert any(".needs" in p for p in problems)


def test_bad_date_is_reported() -> None:
    request = _valid_open() | {"date": "12.07.2026"}
    problems = validate_requests(_queue(request), registry_ids=REGISTRY_IDS)
    assert any(".date" in p for p in problems)


def test_unknown_status_is_reported() -> None:
    request = _valid_open() | {"status": "maybe"}
    problems = validate_requests(_queue(request), registry_ids=REGISTRY_IDS)
    assert any(".status" in p for p in problems)


def test_done_must_point_at_existing_registry_component() -> None:
    done = _valid_open() | {"status": "done", "resolution": {"component": "unicorn-plot"}}
    problems = validate_requests(_queue(done), registry_ids=REGISTRY_IDS)
    assert any("unicorn-plot" in p for p in problems)


def test_rejected_requires_a_reason() -> None:
    rejected = _valid_open() | {"status": "rejected", "resolution": {}}
    problems = validate_requests(_queue(rejected), registry_ids=REGISTRY_IDS)
    assert any(".resolution.reason" in p for p in problems)


def test_open_request_must_not_carry_a_resolution() -> None:
    request = _valid_open() | {"resolution": {"component": "parabola"}}
    problems = validate_requests(_queue(request), registry_ids=REGISTRY_IDS)
    assert any(".resolution" in p for p in problems)


def test_duplicate_ids_are_reported() -> None:
    problems = validate_requests(
        _queue(_valid_open(), _valid_open()), registry_ids=REGISTRY_IDS
    )
    assert any("duplicate" in p for p in problems)


def test_load_raises_on_invalid_json(tmp_path: Path) -> None:
    bad = tmp_path / "requests.json"
    bad.write_text('{"requests": [', encoding="utf-8")
    with pytest.raises(DiagramRequestsError) as exc:
        load_requests(bad, registry_path=REGISTRY)
    assert any("invalid JSON" in p for p in exc.value.problems)


def test_load_raises_on_schema_problem(tmp_path: Path) -> None:
    bad = tmp_path / "requests.json"
    bad.write_text(json.dumps({"requests": [{"id": "req-x", "status": "open"}]}), encoding="utf-8")
    with pytest.raises(DiagramRequestsError):
        load_requests(bad, registry_path=REGISTRY)
