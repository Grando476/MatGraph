"""Tier 2 (content) QA: the canonical answers sidecar verifies green.

The fixture samples/answers/sample.answers.json plays the same role for the answer-verification
gate as samples/sample.tex does for the LaTeX gate: it is the canonical artifact that must always
pass, and it exercises every answer_check kind of the sidecar contract (docs/authoring-workflow.md)
including the surfaced-but-not-failing `unverifiable` path.
"""

from pathlib import Path

import pytest

from mathpdf.qa import verify_answers_file

pytestmark = pytest.mark.content

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "samples" / "answers" / "sample.answers.json"


def test_canonical_sidecar_passes_verification() -> None:
    report = verify_answers_file(FIXTURE)
    assert report.schema_problems == []
    assert report.passed, report.render()
    counts = report.counts()
    assert counts["failed"] == 0
    assert counts["verified"] == 4


def test_canonical_sidecar_surfaces_the_unverifiable_entry() -> None:
    report = verify_answers_file(FIXTURE)
    unverifiable = [r for r in report.results if r.status == "unverifiable"]
    assert len(unverifiable) == 1  # flagged for the human, not silently shipped
    assert "WARN" in report.render()
