"""Output naming — the slug contract for build paths.

`docs/authoring-workflow.md` § "Output naming" defines `build/<temat>/<subtemat>/<edition>/<subtemat>.*` path
segments as ASCII slugs of the input-series names. That rule lived only as prose an author had to
follow by hand; this module makes it executable so the register (and any future tooling) can
*derive* the expected path instead of trusting what was typed.
"""

from __future__ import annotations

import re
import unicodedata

# Polish letters whose ASCII fold is not obtainable by stripping combining marks.
_TRANSLITERATE = str.maketrans({"ł": "l", "ø": "o", "đ": "d", "ß": "ss"})
_NON_SLUG = re.compile(r"[^a-z0-9]+")

# Longest path segment. Longer names are cut back to the last whole word that fits, so a subtemat
# named as a concept list still gets a readable, human-typable path.
MAX_SLUG_LEN = 50


def slugify(name: str) -> str:
    """Slugify one path segment: lowercase, ASCII, non-alphanumeric runs collapsed to '-',
    truncated to at most ``MAX_SLUG_LEN`` characters at a word boundary.

    >>> slugify("Notacja wykładnicza")
    'notacja-wykladnicza'
    >>> slugify("Potęgi i pierwiastki")
    'potegi-i-pierwiastki'
    >>> slugify("Definicja liczb naturalnych, całkowitych, wielokrotności, podzielności")
    'definicja-liczb-naturalnych-calkowitych'
    """
    folded = unicodedata.normalize("NFKD", name.lower().translate(_TRANSLITERATE))
    ascii_only = "".join(c for c in folded if not unicodedata.combining(c))
    slug = _NON_SLUG.sub("-", ascii_only).strip("-")
    if len(slug) <= MAX_SLUG_LEN:
        return slug
    head = slug[: MAX_SLUG_LEN + 1]  # +1: keep a word that ends exactly at the limit
    cut = head.rfind("-")
    # A single unbreakable word longer than the limit is hard-cut.
    return (head[:cut] if cut > 0 else slug[:MAX_SLUG_LEN]).strip("-")


#: The editions of one subtemat. "detail" is the full document, "lite" the very simplified one.
EDITIONS = ("detail", "lite")


def subtemat_stem(temat: str, subtemat: str) -> str:
    """The subtemat identity ``<temat>/<subtemat>`` (slugs), shared by both editions."""
    return "/".join(slugify(part) for part in (temat, subtemat))


def stem_for(temat: str, subtemat: str, edition: str = "detail") -> str:
    """The build-path stem (no extension) of one edition of a subtemat, relative to ``build/``:
    ``<temat>/<subtemat>/<edition>/<subtemat>`` (files: ``<stem>.tex``, ``.pdf``, ...)."""
    if edition not in EDITIONS:
        raise ValueError(f"unknown edition {edition!r}, expected one of {EDITIONS}")
    sub = slugify(subtemat)
    return f"{subtemat_stem(temat, subtemat)}/{edition}/{sub}"
