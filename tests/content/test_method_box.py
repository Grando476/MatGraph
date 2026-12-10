"""Tier 2 (content) — the `method` environment of matgraph.cls (indigo card, numbered step badges).

Compiled for real with lualatex: a titled box with an enumerate (step badges), a plain prose box,
and boxes swept across the page so the page-break policy is exercised (a method box is short and
must never split).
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
_STEPS = r"""
\begin{method}[wypisywanie dzielników parami]
\begin{enumerate}
  \item Sprawdzamy kolejno $d = 1, 2, 3, \dots$ i zapisujemy parę $d$ oraz $n : d$.
  \item Górny wiersz rośnie, dolny maleje.
  \item \textbf{Kończymy, gdy $d \cdot d$ przekroczy $n$}.
\end{enumerate}
\end{method}
"""
_PROSE = r"""
\begin{method}
Dzielimy przez najmniejszą liczbę pierwszą, która dzieli liczbę, aż w wyniku zostanie $1$.
\end{method}
"""


def test_method_box_compiles_and_never_splits(tmp_path: Path) -> None:
    parts = []
    for k in range(2, 30, 3):  # sweep the start height of the box across the page
        parts.append(_FILLER * k)
        parts.append(_STEPS if k % 2 else _PROSE)
    tex = tmp_path / "method_probe.tex"
    tex.write_text(
        "\\documentclass{matgraph}\n\\begin{document}\n" + "\n\n".join(parts) + "\n\\end{document}\n",
        encoding="utf-8",
    )
    report = run_content_qa(tex, compile_pdf=True)
    checks = {c.name: c for c in report.checks}
    assert checks["compiles"].passed, checks["compiles"].problems
    assert checks["page_breaks"].passed, checks["page_breaks"].problems
    assert not any(n.startswith("method") for n in checks["page_breaks"].info)
