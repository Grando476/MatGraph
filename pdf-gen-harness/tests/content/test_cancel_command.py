"""Tier 2 (content) — matgraph.cls provides \\cancel and the notebook-style \\mgcancelup/\\mgcanceldown.

The standing preference (state/author-preferences.md) is to show cancelling (skracanie) with
strikethroughs, so the class must make `\\cancel` available and compile it for real with lualatex.
"""

import shutil
from pathlib import Path

import pytest

from mathpdf.qa import run_content_qa

pytestmark = [
    pytest.mark.content,
    pytest.mark.skipif(shutil.which("lualatex") is None, reason="lualatex not installed"),
]


def test_cancel_compiles_in_display_and_inline_math(tmp_path: Path) -> None:
    tex = tmp_path / "cancel_probe.tex"
    tex.write_text(
        "\\documentclass{matgraph}\n\\begin{document}\n"
        "Skracamy: $\\dfrac{\\cancel{5}\\cdot 2}{3\\cdot\\cancel{5}} = \\dfrac{2}{3}$.\n\n"
        "\\[\n  \\frac{\\cancel{12}^{\\,1}}{\\cancel{18}_{\\,3}} \\cdot \\frac{9}{4}\n\\]\n"
        "\\[\n  \\frac{\\mgcancelup{14}{2} \\cdot \\mgcancelup{25}{5}}"
        "{\\mgcanceldown{15}{3} \\cdot \\mgcanceldown{21}{3}} = \\frac{10}{9}\n\\]\n"
        "\\end{document}\n",
        encoding="utf-8",
    )
    report = run_content_qa(tex, compile_pdf=True)
    checks = {c.name: c for c in report.checks}
    assert checks["compiles"].passed, checks["compiles"].problems
