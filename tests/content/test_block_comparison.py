"""Tier 2 (content) test — a comparison round compiles end to end with real lualatex.

Two tiny variants (one good, one with a wrong answer) go through the per-variant gates and the
comparison PDF is assembled. The good one must pass, the wrong answer must be caught, and the PDF
must exist (a failed variant is still shown, flagged — the human sees everything).
"""

import json
import random
import shutil
from pathlib import Path

import pytest

from mathpdf.blocks import variants as V

pytestmark = [
    pytest.mark.content,
    pytest.mark.skipif(shutil.which("lualatex") is None, reason="lualatex not installed"),
]

FRAGMENT = r"""\section{Ile liczba ma dzielników}

Liczba $12 = 2^2 \cdot 3$ ma $(2+1)(1+1) = 6$ dzielników.

% answers: ex1
\begin{problem}[Poziom podstawowy]
Ile dzielników naturalnych ma liczba $18$?
\begin{solution}
$18 = 2 \cdot 3^2$, więc dzielników jest $(1+1)(2+1) = 6$.
\end{solution}
\end{problem}
"""


def _sidecar(expected: str) -> str:
    return json.dumps({
        "subtemat": "Rozkład na czynniki pierwsze", "track": "podstawowa",
        "exercises": [{
            "id": "ex1", "statement": "Ile dzielników ma 18?", "final_answer_tex": "$6$",
            "answer_check": {"kind": "sympy_equiv", "expr": "(1+1)*(2+1)", "expected": expected},
        }],
    })


def test_round_gates_variants_and_builds_comparison_pdf(tmp_path: Path) -> None:
    rdir = tmp_path / "round-1"
    for name, expected in (("v1", "6"), ("v2", "7")):
        vdir = rdir / name
        vdir.mkdir(parents=True)
        (vdir / V.SEED_FILE).write_text(f"seed: {name}\n")
        (vdir / V.FRAGMENT).write_text(FRAGMENT)
        (vdir / V.SIDECAR).write_text(_sidecar(expected))

    manifest = V.build_round(rdir, "Ile liczba ma dzielników", rng=random.Random(0))

    gates = manifest["gates"]
    assert isinstance(gates, dict)
    assert gates["v1"]["ok"], gates["v1"]["problems"]
    assert not gates["v2"]["ok"] and any("answers" in p for p in gates["v2"]["problems"])
    letters = manifest["letters"]
    assert isinstance(letters, dict) and sorted(letters) == ["A", "B"]
    assert (rdir / "comparison.pdf").is_file()
    assert json.loads((rdir / V.MANIFEST).read_text())["letters"] == manifest["letters"]


def test_long_block_title_does_not_overflow_the_chapter_band(tmp_path: Path) -> None:
    # The standalone wrapper puts the block title in \mgchapter; a long title must wrap
    # inside the band instead of tripping the zero-overfull compile gate (round 1 of
    # jak-rozkladac failed all 5 variants on this).
    title = "Jak rozkładać liczbę na czynniki pierwsze"
    vdir = tmp_path / "v1"
    vdir.mkdir()
    (vdir / V.SEED_FILE).write_text("seed: long\n")
    (vdir / V.FRAGMENT).write_text(FRAGMENT)
    (vdir / V.SIDECAR).write_text(_sidecar("6"))

    gate = V.gate_variant(vdir, title)

    assert gate.ok, gate.problems


def test_square_is_defined_and_long_dash_is_gated(tmp_path: Path) -> None:
    # Rounds 1-4 of jak-rozkladac hit `\square` (undefined under unicode-math) and the
    # standing no-em-dash rule had to be checked by hand; both are now handled by the gate.
    with_square = FRAGMENT.replace("Ile dzielników", r"Uzupełnij $2^{\square}$. Ile dzielników")
    ok_dir, dash_dir = tmp_path / "v1", tmp_path / "v2"
    for vdir, text in ((ok_dir, with_square), (dash_dir, FRAGMENT.replace("ma $(2+1)", "— ma $(2+1)"))):
        vdir.mkdir()
        (vdir / V.SEED_FILE).write_text("seed: sq\n")
        (vdir / V.FRAGMENT).write_text(text)
        (vdir / V.SIDECAR).write_text(_sidecar("6"))

    ok_gate = V.gate_variant(ok_dir, "Test")
    assert ok_gate.ok, ok_gate.problems
    dash_gate = V.gate_variant(dash_dir, "Test")
    assert not dash_gate.ok and any("long_dashes" in p for p in dash_gate.problems)
