"""MatGraph house-style compliance checks (content-QA — diagram layer).

Pure string analysis over a generated ``.tex``. The contract (docs/diagram-library.md,
vendor/matgraph/registry.json): diagrams express colour through the class's named ``mg/*`` styles
and ``mgColor*`` tokens — never raw ``xcolor`` names, hex values, or ad-hoc colour models. This
lints the freeform-escape-hatch case (hand-written ``tikzpicture`` / ``axis`` blocks in the
generated source); documents that only call registered components have no raw blocks to lint and
pass trivially.

Stroke-width linting is intentionally out of scope for v1 (too noisy, not a house-style break the
way a raw colour is); colour drift is the failure mode that matters. Each function returns a list
of human-readable problem strings (empty means the check passed).
"""

from __future__ import annotations

import re

from mathpdf.qa.structure import _strip_comments

_MATGRAPH_CLASS_RE = re.compile(r"\\documentclass(?:\[[^\]]*\])?\{matgraph\}")

# Raw xcolor names that must not appear in colour positions inside diagram blocks.
# `white`/`none` are allowed (hollow endpoint fills, empty fills).
_RAW_COLOR_NAMES = {
    "black", "red", "green", "blue", "cyan", "magenta", "yellow", "gray", "grey",
    "orange", "violet", "purple", "brown", "lime", "pink", "teal", "olive",
    "darkgray", "lightgray", "darkgrey", "lightgrey",
}
_ALLOWED_COLORS = {"white", "none"}

# A diagram block = a tikzpicture or a pgfplots axis environment body.
_BLOCK_RE = re.compile(
    r"\\begin\{(tikzpicture|axis)\}(?P<body>.*?)\\end\{\1\}", re.DOTALL
)

# Colour used as `key=value`: color=NAME, fill=NAME, draw=NAME, text=NAME.
_KEYED_COLOR_RE = re.compile(r"(?<![A-Za-z])(?:color|fill|draw|text)\s*=\s*([A-Za-z]+)")
# Colour via \color{NAME} / \textcolor{NAME}{...}.
_CMD_COLOR_RE = re.compile(r"\\(?:text)?color\{([A-Za-z]+)\}")
# Bare first option of a path command: \fill[NAME] / \draw[NAME] / \filldraw[NAME].
_BARE_COLOR_RE = re.compile(r"\\(?:draw|fill|filldraw|shade)\s*\[\s*([A-Za-z]+)\s*[,\]]")
# Ad-hoc colour models / hex literals inside a block.
_RAW_MODEL_RE = re.compile(r"(?<![A-Za-z])(?:HTML|rgb|RGB|cmyk)\s*[,}]|#[0-9A-Fa-f]{6}")
# \definecolor anywhere in the document body (colours belong to the class).
_DEFINECOLOR_RE = re.compile(r"\\definecolor\b")
# Em dash: the Unicode character or the LaTeX ligature `---`.
_LONG_DASH_RE = re.compile(r"—|---")


def is_matgraph_source(source: str) -> bool:
    """True if the source declares ``\\documentclass{matgraph}`` (lualatex + house style)."""
    return _MATGRAPH_CLASS_RE.search(_strip_comments(source)) is not None


def _diagram_blocks(source: str) -> list[str]:
    text = _strip_comments(source)
    return [m.group("body") for m in _BLOCK_RE.finditer(text)]


def check_raw_colors(source: str) -> list[str]:
    """No raw xcolor names / hex / colour models inside tikzpicture or axis blocks."""
    problems: list[str] = []
    for i, block in enumerate(_diagram_blocks(source), start=1):
        found: set[str] = set()
        for rx in (_KEYED_COLOR_RE, _CMD_COLOR_RE, _BARE_COLOR_RE):
            for name in rx.findall(block):
                low = name.lower()
                if low in _RAW_COLOR_NAMES and low not in _ALLOWED_COLORS:
                    found.add(name)
        for name in sorted(found):
            problems.append(
                f"diagram block #{i}: raw colour {name!r} — use an mg/* style or mgColor* token"
            )
        if _RAW_MODEL_RE.search(block):
            problems.append(
                f"diagram block #{i}: ad-hoc colour model / hex literal — use a named token"
            )
    return problems


def check_definecolor_in_body(source: str) -> list[str]:
    """No \\definecolor in the document body — colours are defined once, in the class."""
    text = _strip_comments(source)
    idx = text.find(r"\begin{document}")
    body = text[idx:] if idx != -1 else text
    if _DEFINECOLOR_RE.search(body):
        return [r"\definecolor in document body — define colours in the class, not per document"]
    return []


def check_long_dashes(source: str) -> list[str]:
    """No em dashes (``—`` / ``---``) in the document body — standing author preference
    (state/author-preferences.md, 2026-10-05). The preamble (e.g. ``pdftitle``) is exempt."""
    text = _strip_comments(source)
    idx = text.find(r"\begin{document}")
    body = text[idx:] if idx != -1 else text
    problems: list[str] = []
    for lineno, line in enumerate(body.splitlines(), start=1):
        if _LONG_DASH_RE.search(line):
            snippet = line.strip()
            snippet = snippet if len(snippet) <= 70 else snippet[:67] + "..."
            problems.append(
                f"body line {lineno}: long dash in {snippet!r} — rephrase with a comma, colon "
                "or a separate sentence"
            )
    return problems


def run_style_checks(source: str) -> dict[str, list[str]]:
    """Run MatGraph style checks. Returns {} for non-MatGraph sources (nothing to enforce)."""
    if not is_matgraph_source(source):
        return {}
    return {
        "diagram_raw_colors": check_raw_colors(source),
        "definecolor_in_body": check_definecolor_in_body(source),
        "long_dashes": check_long_dashes(source),
    }
