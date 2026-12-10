"""Tier 1 (engineering) tests for PDF placement after compilation.

The artifact-triple contract (docs/authoring-workflow.md) requires the rendered PDF to sit next
to its authored .tex under build/<temat>/; samples and other sources keep the historical
flat build/ placement.
"""

from pathlib import Path

import pytest

from mathpdf.qa.compile import pdf_destination

pytestmark = pytest.mark.engineering


def test_authored_sources_keep_sibling_pdf(tmp_path: Path) -> None:
    build = tmp_path / "build"
    tex = build / "potegi" / "notacja-wykladnicza.tex"
    assert pdf_destination(tex, build_dir=build) == tex.with_suffix(".pdf")


def test_other_sources_go_flat_into_build(tmp_path: Path) -> None:
    build = tmp_path / "build"
    tex = tmp_path / "samples" / "sample.tex"
    assert pdf_destination(tex, build_dir=build) == build / "sample.pdf"
