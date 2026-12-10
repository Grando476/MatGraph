"""Tier 1 (engineering) tests for the block-preference loop machinery (docs/block-preference-loop.md).

Pure logic only — fragment contract, seeds, shuffling, comparison assembly, and validation of the
committed state (preference log + golden registry). Compiling a round is a Tier 2 concern
(tests/content/test_block_comparison.py).
"""

import copy
import json
import random
from pathlib import Path
from typing import Any

import pytest

from mathpdf.blocks import variants as V
from mathpdf.blocks.record import (
    load_state,
    round_id,
    validate_golden_registry,
    validate_preferences_log,
)

pytestmark = pytest.mark.engineering

ROOT = Path(__file__).resolve().parents[2]
STEM = "liczby-naturalne-i-calkowite/rozklad-na-czynniki-pierwsze"

GOOD_FRAGMENT = r"""\section{Ile liczba ma dzielników}
Tekst.

% answers: ex1
\begin{problem}[Poziom podstawowy]
Ile dzielników ma $12$?
\begin{solution}
$6$.
\end{solution}
\end{problem}
"""


# ---- fragment contract ------------------------------------------------------

def test_good_fragment_has_no_shape_problems() -> None:
    assert V.check_fragment_shape(GOOD_FRAGMENT) == []


@pytest.mark.parametrize(
    ("fragment", "needle"),
    [
        ("\\documentclass{matgraph}\n\\section{X}", "documentclass"),
        ("\\mgchapter{X}\n\\section{X}", "mgchapter"),
        ("Tekst bez sekcji.", "must start with \\section"),
        ("\\section{X}\n\\begin{problem}x\\end{problem}", "needs a '% answers: exN' tag"),
        ("\\section{X}\n% answers: ex1\n\\begin{problem}a\\end{problem}\n"
         "% answers: ex1\n\\begin{problem}b\\end{problem}", "duplicate answer tags"),
    ],
)
def test_bad_fragments_are_rejected(fragment: str, needle: str) -> None:
    assert any(needle in p for p in V.check_fragment_shape(fragment))


def test_wrap_fragment_is_a_matgraph_document() -> None:
    doc = V.wrap_fragment(GOOD_FRAGMENT, "Tytuł")
    assert doc.startswith("\\documentclass{matgraph}") and "\\mgchapter{Tytuł}" in doc
    assert doc.rstrip().endswith("\\end{document}")


# ---- seeds, rounds, shuffle --------------------------------------------------

def test_create_round_makes_five_distinct_seeds(tmp_path: Path) -> None:
    rdir = V.create_round(tmp_path, STEM, "liczba-dzielnikow", rng=random.Random(1))
    assert rdir.name == "round-1"
    seeds = [(rdir / f"v{i}" / V.SEED_FILE).read_text() for i in range(1, 6)]
    assert len(set(seeds)) == 5 and all(s.startswith("seed: ") for s in seeds)
    assert all(f"variant: v{i}" in seeds[i - 1] for i in range(1, 6))
    assert V.create_round(tmp_path, STEM, "liczba-dzielnikow").name == "round-2"


def test_read_seed_finds_the_seed_line_anywhere(tmp_path: Path) -> None:
    # A note line above the seed (as hand-added in early rounds) must not become the seed.
    (tmp_path / V.SEED_FILE).write_text("variant: v2\nseed: abc12345\n- nudge\n")
    assert V.read_seed(tmp_path) == "abc12345"


def test_letters_are_a_shuffled_bijection() -> None:
    variants = [f"v{i}" for i in range(1, 6)]
    maps = [V.assign_letters(variants, random.Random(s)) for s in range(20)]
    assert all(sorted(m) == list("ABCDE") and sorted(m.values()) == variants for m in maps)
    assert len({tuple(m.values()) for m in maps}) > 1  # order really is shuffled


def test_comparison_source_has_cover_and_one_band_per_variant() -> None:
    letters = {"A": "v2", "B": "v1"}
    gates = {"v1": V.VariantGate("v1", True), "v2": V.VariantGate("v2", False, ["x"])}
    src = V.comparison_source("Liczba dzielników", letters, {"v1": "\\section{1}", "v2": "\\section{2}"}, gates)
    assert "\\mgchapter{Porównanie: Liczba dzielników}" in src
    assert src.count("\\clearpage") == 2
    band_a, band_b = src.index("\\mgchapter{Wariant A}"), src.index("\\mgchapter{Wariant B}")
    assert band_a < src.index("\\section{2}") < band_b < src.index("\\section{1}")
    assert "nie przeszedł bramek" in src  # the failed variant is flagged on the cover


# ---- committed state validation ---------------------------------------------

def _state(tmp_path: Path) -> dict[str, Any]:
    winner = tmp_path / "golden_blocks" / "winners" / STEM / "liczba-dzielnikow-r1.tex"
    winner.parent.mkdir(parents=True)
    winner.write_text(GOOD_FRAGMENT)
    return {
        "blocks": {STEM: [{"id": "liczba-dzielnikow", "title": "Ile liczba ma dzielników"}]},
        "rounds": [{
            "id": round_id(STEM, "liczba-dzielnikow", 1), "date": "2026-10-04", "stem": STEM,
            "block": "liczba-dzielnikow", "round": 1,
            "variants": [{"letter": L, "variant": f"v{i}", "seed": f"s{i}", "gates_ok": True}
                         for i, L in enumerate("ABCDE", start=1)],
            "winner": "C", "why": "Najjaśniejszy obrazek.", "borrow": "",
            "winner_path": str(winner.relative_to(tmp_path)), "promoted_golden": False,
        }],
    }


def test_valid_log_passes(tmp_path: Path) -> None:
    assert validate_preferences_log(_state(tmp_path), repo_root=tmp_path) == []


@pytest.mark.parametrize(
    ("mutate", "needle"),
    [
        (lambda s: s["rounds"][0].update(why=" "), "'why' is required"),
        (lambda s: s["rounds"][0].update(winner="F"), "not one of the shown letters"),
        (lambda s: s["rounds"][0]["variants"][0].update(letter="AB"), "needs letter (A-E)"),
        (lambda s: s["rounds"][0].update(block="nieznany"), "not in the confirmed block list"),
        (lambda s: s["rounds"][0].update(id="x"), "id must be"),
        (lambda s: s["rounds"][0].update(winner_path="golden_blocks/nope.tex"), "winner_path"),
        (lambda s: s["rounds"][0].update(winner=None), "no winner has no winner_path"),
        (lambda s: s["rounds"].append(copy.deepcopy(s["rounds"][0])), "duplicate id"),
        (lambda s: s["blocks"][STEM].append({"id": "Bad Id", "title": "t"}), "slug 'id'"),
    ],
)
def test_invalid_log_is_rejected(tmp_path: Path, mutate: Any, needle: str) -> None:
    state = _state(tmp_path)
    mutate(state)
    assert any(needle in p for p in validate_preferences_log(state, repo_root=tmp_path))


def test_none_verdict_is_a_valid_round(tmp_path: Path) -> None:
    state = _state(tmp_path)
    state["rounds"][0].update(winner=None, winner_path=None, why="Wszystkie za długie.")
    assert validate_preferences_log(state, repo_root=tmp_path) == []


def _golden(state: dict[str, Any]) -> dict[str, Any]:
    r = state["rounds"][0]
    return {"target": 8, "golden": [{
        "id": f"{STEM}--liczba-dzielnikow", "stem": STEM, "block": "liczba-dzielnikow",
        "title": "Ile liczba ma dzielników", "path": r["winner_path"], "tags": ["method", "visual"],
        "source_round": r["id"], "date": "2026-10-04",
    }]}


def test_golden_must_trace_to_a_promoted_round(tmp_path: Path) -> None:
    state = _state(tmp_path)
    golden = _golden(state)
    assert any("promoted_golden: true" in p for p in
               validate_golden_registry(golden, rounds=state["rounds"], repo_root=tmp_path))
    state["rounds"][0]["promoted_golden"] = True
    assert validate_golden_registry(golden, rounds=state["rounds"], repo_root=tmp_path) == []
    golden["golden"][0]["tags"] = ["pretty"]
    assert any("tags" in p for p in validate_golden_registry(golden, rounds=state["rounds"], repo_root=tmp_path))


def test_promoted_round_without_golden_entry_is_caught(tmp_path: Path) -> None:
    state = _state(tmp_path)
    state["rounds"][0]["promoted_golden"] = True
    problems = validate_golden_registry({"golden": []}, rounds=state["rounds"], repo_root=tmp_path)
    assert any("no golden entry" in p for p in problems)


def test_checked_in_state_is_valid() -> None:
    prefs, golden = load_state(ROOT / "state" / "block-preferences.json",
                               ROOT / "golden_blocks" / "registry.json", repo_root=ROOT)
    assert isinstance(prefs["rounds"], list) and isinstance(golden["golden"], list)
    assert json.loads((ROOT / "golden_blocks" / "registry.json").read_text())["target"] == 8


def test_section_numbers_restart_for_every_variant() -> None:
    letters = {"A": "v1", "B": "v2"}
    gates = {v: V.VariantGate(v, True) for v in letters.values()}
    src = V.comparison_source("T", letters, {"v1": "\\section{1}", "v2": "\\section{2}"}, gates)
    assert src.count("\\setcounter{section}{0}") == 2
