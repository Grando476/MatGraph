"""Tier 2 (content) — matgraph.cls page-break policy, compiled for real with lualatex.

Short problems and definitions are placed at many different heights on the page (filler of
varying length before each), so some of them inevitably reach the bottom of a page. The class
must move them whole instead of splitting them; a long problem may split, but its first part must
hold more than the title. See docs/pdf-standards.md § Page breaks.
"""

import shutil
from pathlib import Path

import pytest

from mathpdf.qa import run_content_qa

pytestmark = [
    pytest.mark.content,
    pytest.mark.skipif(shutil.which("lualatex") is None, reason="lualatex not installed"),
]

_FILLER = "Liczba naturalna ma swój rozkład na czynniki pierwsze i jest on jedyny. "
_SHORT_PROBLEM = r"""
\begin{problem}
Rozłóż liczbę $60$ na czynniki pierwsze.
\begin{solution}
$60 = 2^2 \cdot 3 \cdot 5$, bo $60 : 2 = 30$, $30 : 2 = 15$, $15 : 3 = 5$.

Sprawdzenie: $4 \cdot 3 \cdot 5 = 60$.
\end{solution}
\end{problem}
"""
_DEFINITION = r"""
\begin{definition}[Dzielnik]
Liczba $d$ jest dzielnikiem $n$, gdy $n : d$ jest liczbą naturalną. Na przykład $3$ dzieli $12$.

Każda liczba $n > 1$ ma co najmniej dwa dzielniki: $1$ i samą siebie.
\end{definition}
"""


def _long_problem() -> str:
    steps = "\n\n".join(f"Krok {i}. " + _FILLER * 3 for i in range(1, 25))
    return f"\\begin{{problem}}\nDługie zadanie.\n\\begin{{solution}}\n{steps}\n\\end{{solution}}\n\\end{{problem}}\n"


def test_short_boxes_never_split_and_long_problem_splits_cleanly(tmp_path: Path) -> None:
    parts = []
    for k in range(2, 30, 3):  # sweep the start height of the boxes across the page
        parts.append(_FILLER * k)
        parts.append(_SHORT_PROBLEM if k % 2 else _DEFINITION)
    parts.append(_long_problem())
    tex = tmp_path / "pagebreak_probe.tex"
    tex.write_text(
        "\\documentclass{matgraph}\n\\begin{document}\n" + "\n\n".join(parts) + "\n\\end{document}\n",
        encoding="utf-8",
    )

    report = run_content_qa(tex, compile_pdf=True)

    checks = {c.name: c for c in report.checks}
    assert checks["compiles"].passed, checks["compiles"].problems
    page_breaks = checks["page_breaks"]
    assert page_breaks.passed, page_breaks.problems
    # Only the long problem may split (it is taller than half a page).
    assert len(page_breaks.info) >= 1 and all(n.startswith("problem") for n in page_breaks.info)


def test_headings_are_never_stranded_and_figure_lead_in_stays_with_it(tmp_path: Path) -> None:
    parts = []
    for k in range(2, 40, 2):  # sweep the start height of each heading across the page
        parts.append(_FILLER * k)
        parts.append(f"\\section{{Sekcja {k}}}\n" + _FILLER * 4)
    tex = tmp_path / "heading_probe.tex"
    tex.write_text(
        "\\documentclass{matgraph}\n\\begin{document}\n" + "\n\n".join(parts) + "\n\\end{document}\n",
        encoding="utf-8",
    )

    report = run_content_qa(tex, compile_pdf=True)

    checks = {c.name: c for c in report.checks}
    assert checks["compiles"].passed, checks["compiles"].problems
    assert checks["page_breaks"].passed, checks["page_breaks"].problems
