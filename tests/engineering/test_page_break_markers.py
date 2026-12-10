"""Tier 1 — parsing of the MGBREAK page-break markers that matgraph.cls writes to the log."""

import pytest

from mathpdf.qa.pagebreaks import (
    MIN_FIRST_PART_PT,
    MIN_HEAD_ROOM_PT,
    BoxSplit,
    check_page_breaks,
    parse_splits,
    stranded_headings,
)

LOG = """\
(./doc.aux)
MGBREAK env=problem page=3 first=93.2876pt
Some other line
MGBREAK env=definition page=5 first=120.0pt
MGBREAK env=proof page=7 first=31.5pt
"""


def test_parse_splits_reads_every_marker_in_order() -> None:
    assert parse_splits(LOG) == [
        BoxSplit("problem", 3, 93.2876),
        BoxSplit("definition", 5, 120.0),
        BoxSplit("proof", 7, 31.5),
    ]


def test_no_markers_means_no_splits() -> None:
    assert check_page_breaks("(./doc.aux)\nOutput written on doc.pdf") == ([], [])


def test_never_split_box_and_tiny_first_part_fail_others_are_info() -> None:
    problems, info = check_page_breaks(LOG)
    assert len(problems) == 2
    assert "definition" in problems[0] and "must never split" in problems[0]
    assert "proof" in problems[1] and f"{MIN_FIRST_PART_PT:.0f}pt" in problems[1]
    assert info == ["problem split at the end of page 3 (first part 93pt)"]


HEAD_LOG = """\
MGHEAD kind=section page=1 left=594.9pt moved=0
MGHEAD kind=section page=3 left=77.3pt moved=1
MGHEAD kind=subsection page=4 left=40.0pt moved=0
"""


def test_heading_with_little_room_that_was_not_moved_is_stranded() -> None:
    found = stranded_headings(HEAD_LOG)
    assert len(found) == 1
    assert "subsection heading on page 4 stranded" in found[0]
    assert f"{MIN_HEAD_ROOM_PT:.0f}pt" in found[0]


def test_moved_heading_and_roomy_heading_are_fine() -> None:
    assert stranded_headings("MGHEAD kind=section page=3 left=77.3pt moved=1\n") == []
    assert stranded_headings("MGHEAD kind=section page=1 left=500.0pt moved=0\n") == []


def test_stranded_heading_fails_the_page_break_check() -> None:
    problems, _ = check_page_breaks(HEAD_LOG)
    assert len(problems) == 1 and "stranded" in problems[0]


def _fake_pdftotext(monkeypatch: pytest.MonkeyPatch, last_line: str) -> None:
    import subprocess
    from types import SimpleNamespace

    def page(lines: list[tuple[float, str]]) -> str:
        body = "".join(
            f'<block><line xMin="1" yMin="{y - 10}" xMax="9" yMax="{y}">'
            + "".join(f'<word xMin="1" yMin="0" xMax="2" yMax="1">{w}</word>' for w in text.split())
            + "</line></block>"
            for y, text in lines
        )
        return f'<page width="595" height="842"><flow>{body}</flow></page>'

    xml = (
        page([(100.0, "Zwykla linia."), (700.0, last_line), (800.0, "2")])  # 800 = page number
        + page([(100.0, "Druga strona.")])
    )
    monkeypatch.setattr(
        subprocess, "run", lambda *a, **k: SimpleNamespace(stdout=xml, returncode=0)
    )


def test_page_ending_with_a_colon_lead_in_is_stranded(monkeypatch: pytest.MonkeyPatch) -> None:
    from pathlib import Path

    from mathpdf.qa.pagebreaks import stranded_leadins

    _fake_pdftotext(monkeypatch, "Zapisujemy to tak:")
    found = stranded_leadins(Path("x.pdf"))
    assert len(found) == 1 and "page 1 ends with a lead-in" in found[0]
    assert check_page_breaks("", Path("x.pdf"))[0] == found


def test_page_not_ending_with_a_colon_is_fine(monkeypatch: pytest.MonkeyPatch) -> None:
    from pathlib import Path

    from mathpdf.qa.pagebreaks import stranded_leadins

    _fake_pdftotext(monkeypatch, "Odpowiedź: C.")
    assert stranded_leadins(Path("x.pdf")) == []
