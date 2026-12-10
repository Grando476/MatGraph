"""Tier 2 (content) tests — validate the produced LaTeX/PDF artifact.

This exercises the content-QA gate as a pipeline stage: it compiles the canonical sample and
asserts the quality gates hold. See docs/testing-strategy.md.
"""

import shutil
from pathlib import Path

import pytest

from mathpdf.qa import run_content_qa

pytestmark = pytest.mark.content

ROOT = Path(__file__).resolve().parents[2]
SAMPLE = ROOT / "samples" / "sample.tex"

_HAVE_PDFLATEX = shutil.which("pdflatex") is not None


def test_sample_structural_checks_pass() -> None:
    # Structural layer does not need pdflatex.
    report = run_content_qa(SAMPLE, compile_pdf=False)
    assert report.passed, report.render()


@pytest.mark.skipif(not _HAVE_PDFLATEX, reason="pdflatex not available")
def test_sample_compiles_and_qa_passes() -> None:
    report = run_content_qa(SAMPLE, compile_pdf=True)
    assert report.passed, report.render()
    assert report.pdf_path is not None and report.pdf_path.is_file()
