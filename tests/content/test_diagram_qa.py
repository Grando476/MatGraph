"""Tier 2 (content) tests — the MatGraph lualatex diagram-QA path.

Covers the three checks the diagram layer adds on top of the base content-QA gate: house-style
compliance (pure string checks), lualatex compilation of registered components, and the
golden-render guard. See docs/diagram-library.md and vendor/matgraph/registry.json.
"""

import shutil
from pathlib import Path

import pytest

from mathpdf.qa import run_content_qa, run_registry_qa
from mathpdf.qa.golden import compare_to_golden
from mathpdf.qa.style import is_matgraph_source, run_style_checks

pytestmark = pytest.mark.content

ROOT = Path(__file__).resolve().parents[2]
LIBRARY = ROOT / "vendor" / "matgraph"
REGISTRY = LIBRARY / "registry.json"
NUMBER_LINE = LIBRARY / "samples" / "diagrams" / "number_line.tex"

_HAVE_LUALATEX = shutil.which("lualatex") is not None
_HAVE_PDFTOPPM = shutil.which("pdftoppm") is not None

_MG_HEADER = r"\documentclass{matgraph}\begin{document}"
_MG_FOOTER = r"\end{document}"


# ---- house-style compliance (pure string checks, no tools) ------------------

def test_style_noop_for_non_matgraph() -> None:
    assert run_style_checks(r"\documentclass{article}\begin{document}x\end{document}") == {}


def test_style_clean_snippet_passes() -> None:
    src = _MG_HEADER + r"""
    \begin{tikzpicture}
      \draw[mg/geoline, ->] (0,0) -- (4,0);
      \filldraw[mgColorPlot1] (1,0) circle (3pt);
      \fill[white] (2,0) circle (2pt);
    \end{tikzpicture}""" + _MG_FOOTER
    checks = run_style_checks(src)
    assert checks and all(not problems for problems in checks.values()), checks


def test_style_flags_raw_color() -> None:
    src = _MG_HEADER + r"\begin{tikzpicture}\draw[red] (0,0)--(1,1);\end{tikzpicture}" + _MG_FOOTER
    problems = run_style_checks(src)["diagram_raw_colors"]
    assert problems and "red" in problems[0]


def test_style_flags_keyed_raw_color() -> None:
    src = _MG_HEADER + r"\begin{tikzpicture}\node[text=blue] at (0,0){x};\end{tikzpicture}" + _MG_FOOTER
    assert run_style_checks(src)["diagram_raw_colors"]


@pytest.mark.parametrize("dash", ["—", "---"])
def test_style_flags_long_dash_in_body(dash: str) -> None:
    src = _MG_HEADER + f"Liczba $7$ {dash} pierwsza." + _MG_FOOTER
    problems = run_style_checks(src)["long_dashes"]
    assert problems and "long dash" in problems[0]


def test_style_long_dash_ignores_preamble_comments_and_en_dash() -> None:
    src = (
        "\\documentclass{matgraph}\n\\hypersetup{pdftitle={Tytuł — MatGraph}}\n"
        "\\begin{document}\n% komentarz --- ok\nStrony 3--5, liczba $-3$.\n\\end{document}\n"
    )
    assert run_style_checks(src)["long_dashes"] == []


def test_style_flags_hex_literal() -> None:
    src = _MG_HEADER + r"\begin{tikzpicture}\fill[color=#ff0000] (0,0) rectangle (1,1);\end{tikzpicture}" + _MG_FOOTER
    assert run_style_checks(src)["diagram_raw_colors"]


def test_style_flags_definecolor_in_body() -> None:
    src = _MG_HEADER + r"\definecolor{foo}{HTML}{123456}" + _MG_FOOTER
    assert run_style_checks(src)["definecolor_in_body"]


def test_is_matgraph_source() -> None:
    assert is_matgraph_source(r"\documentclass{matgraph}")
    assert not is_matgraph_source(r"\documentclass{article}")


# ---- lualatex compile + golden guard (require the toolchain) ----------------

@pytest.mark.skipif(not _HAVE_LUALATEX, reason="lualatex not available")
def test_registry_components_all_pass() -> None:
    reports = run_registry_qa(REGISTRY, repo_root=LIBRARY)
    assert reports, "registry has no components"
    for report in reports:
        assert report.passed, report.render()


@pytest.mark.skipif(not (_HAVE_LUALATEX and _HAVE_PDFTOPPM), reason="lualatex/pdftoppm needed")
def test_golden_guard_detects_mismatch(tmp_path: Path) -> None:
    report = run_content_qa(NUMBER_LINE, compile_pdf=True)
    assert report.pdf_path is not None and report.pdf_path.is_file(), report.render()

    wrong_golden = tmp_path / "wrong.png"
    wrong_golden.write_bytes(b"\x89PNG\r\n\x1a\n not the real render")
    result = compare_to_golden(report.pdf_path, wrong_golden)
    assert not result.ok and not result.skipped, "golden guard should flag a mismatched render"
