"""Tier 1 (engineering) tests for the registry-QA concurrency bound.

Each MatGraph lualatex compile peaks at ~800 MB; an unbounded pool of four OOM-crashed a 6.7 GiB
WSL VM. The pool must scale with available memory and never drop below one worker.
"""

import pytest

from mathpdf.qa import registry

pytestmark = pytest.mark.engineering

GIB = 1 << 30


@pytest.mark.parametrize(
    ("available", "expected"),
    [(None, 1), (0, 1), (1 * GIB, 1), (5 * GIB, 2), (6 * GIB, 3), (64 * GIB, registry.MAX_QA_WORKERS)],
)
def test_workers_use_at_most_half_of_available_memory(
    monkeypatch: pytest.MonkeyPatch, available: int | None, expected: int
) -> None:
    monkeypatch.delenv("MATHPDF_QA_WORKERS", raising=False)
    monkeypatch.setattr(registry, "_mem_available_bytes", lambda: available)
    assert registry.qa_workers() == expected


def test_env_override_wins(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(registry, "_mem_available_bytes", lambda: 64 * GIB)
    monkeypatch.setenv("MATHPDF_QA_WORKERS", "1")
    assert registry.qa_workers() == 1
    monkeypatch.setenv("MATHPDF_QA_WORKERS", "0")
    assert registry.qa_workers() == 1
