"""Page-break QA for MatGraph documents (content-QA — layout).

``matgraph.cls`` prevents bad breaks (no widows/orphans, short boxes never split, a problem up to
half a page moves whole, the solution header never ends a page part) and logs one line per box
that does split::

    MGBREAK env=<environment> page=<page of the first part> first=<height of the first part>pt

It also logs, for every section/subsection heading, the room left on the page when the heading
starts and whether the class moved it to the next page::

    MGHEAD kind=<section|subsection> page=<page> left=<room>pt moved=<0|1>

A heading that stayed with less than ``MIN_HEAD_ROOM_PT`` left would be stranded at the bottom of
a page, away from its text; the class prevents it, and this check fails if that ever regresses.

This module reads those lines from the LuaLaTeX log. A split of a never-split box, or a first part
too small to hold more than the box title, is a failure; every other split is reported as info so
the reviewer (and ``/evaluate``) can see where the document breaks. See docs/pdf-standards.md
§ Page breaks.
"""

from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

_MARK_RE = re.compile(r"^MGBREAK env=(\w+) page=(\d+) first=([\d.]+)pt", re.MULTILINE)

_HEAD_RE = re.compile(r"^MGHEAD kind=(\w+) page=(\d+) left=(-?[\d.]+)pt moved=([01])", re.MULTILINE)
# Room a heading needs under it (spacing + heading + two text lines); keep equal to
# \mg@headspace in matgraph.cls.
MIN_HEAD_ROOM_PT = 220.0

# Boxes the class declares unbreakable; a split means the policy was bypassed.
NEVER_SPLIT = frozenset({"definition", "theorem", "tip", "plot"})
# Below this, the first part holds little more than the box title (one title band + one line).
MIN_FIRST_PART_PT = 60.0


@dataclass(frozen=True)
class BoxSplit:
    env: str
    page: int
    first_pt: float

    def describe(self) -> str:
        return f"{self.env} split at the end of page {self.page} (first part {self.first_pt:.0f}pt)"


def parse_splits(log: str) -> list[BoxSplit]:
    """Every box split the class logged, in document order."""
    return [BoxSplit(env, int(page), float(first)) for env, page, first in _MARK_RE.findall(log)]


def stranded_headings(log: str) -> list[str]:
    """Headings the class left on a page with too little room for their text."""
    return [
        f"{kind} heading on page {page} stranded: only {float(left):.0f}pt left under it "
        f"(needs {MIN_HEAD_ROOM_PT:.0f}pt), it should start the next page"
        for kind, page, left, moved in _HEAD_RE.findall(log)
        if moved == "0" and float(left) < MIN_HEAD_ROOM_PT
    ]


_PAGE_RE = re.compile(r"<page [^>]*height=\"([\d.]+)\"[^>]*>(.*?)</page>", re.DOTALL)
_BLOCK_RE = re.compile(r"<block [^>]*>(.*?)</block>", re.DOTALL)
_LINE_RE = re.compile(r"<line [^>]*yMax=\"([\d.]+)\"[^>]*>(.*?)</line>", re.DOTALL)
_WORD_RE = re.compile(r"<word [^>]*>(.*?)</word>")
# The page footer sits in the bottom margin; body text ends above it.
FOOTER_ZONE_PT = 70.0


def stranded_leadins(pdf_path: Path) -> list[str]:
    """Lead-in lines left alone at the bottom of a page, away from what they introduce.

    A lead-in introduces a box, formula or steps ("... zapisujemy to tak:"). The class cannot know
    which paragraph leads in, so this reads the rendered PDF: the last body line of a page ends
    with a colon. A lead-in that ends in a full stop (e.g. "Na liczbach: |-6| - |2|.") cannot be
    told from a legitimate last line, so it stays a judgement for ``/evaluate``. The fix is
    ``\\mg@needspace`` before the lead-in.
    """
    try:
        xml = subprocess.run(
            ["pdftotext", "-bbox-layout", str(pdf_path), "-"],
            capture_output=True, text=True, check=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return []
    pages = _PAGE_RE.findall(xml)
    problems: list[str] = []
    for number, (height, body) in enumerate(pages, start=1):
        if number == len(pages):
            continue
        limit = float(height) - FOOTER_ZONE_PT
        last: tuple[float, str] | None = None  # (yMax, text) of the lowest body line
        for block in _BLOCK_RE.findall(body):
            lines = _LINE_RE.findall(block)
            for y_max, content in lines:
                if float(y_max) <= limit and (last is None or float(y_max) >= last[0]):
                    text = " ".join(_WORD_RE.findall(content))
                    last = (float(y_max), text)
        if last is None:
            continue
        text = last[1]
        if text.endswith(":"):
            problems.append(
                f"page {number} ends with a lead-in line away from what it introduces: "
                f"\u201e{text[-70:]}\u201d (put \\mg@needspace before it so it moves to the next page)"
            )
    return problems


def check_page_breaks(log: str, pdf_path: Path | None = None) -> tuple[list[str], list[str]]:
    """Return ``(problems, info)``: failing splits, and a note for every acceptable split."""
    problems: list[str] = stranded_headings(log)
    if pdf_path is not None:
        problems += stranded_leadins(pdf_path)
    info: list[str] = []
    for split in parse_splits(log):
        if split.env in NEVER_SPLIT:
            problems.append(f"{split.describe()}: a {split.env} box must never split")
        elif split.first_pt < MIN_FIRST_PART_PT:
            problems.append(
                f"{split.describe()}: first part under {MIN_FIRST_PART_PT:.0f}pt "
                "holds only the title; the box should start on the next page"
            )
        else:
            info.append(split.describe())
    return problems, info
