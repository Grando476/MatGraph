"""Typed model for a validated input series.

Mirrors the input JSON (see docs/requirements.md §2). `waznosc` / `kolor` are carried through
but the pipeline ignores them.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Zadanie:
    """A sample exercise (scope hint — NOT a problem to be solved verbatim)."""

    id: str
    content: str
    correct_answer: str


@dataclass(frozen=True)
class Subtemat:
    """One subtopic = one output document."""

    nazwa: str
    zadania: dict[str, list[Zadanie]]  # skill category -> sample exercises (may be empty)
    waznosc: int | None = None  # ignored by the pipeline
    kolor: str | None = None  # ignored by the pipeline


@dataclass(frozen=True)
class Temat:
    """A topic grouping several subtematy."""

    nazwa: str
    subtematy: list[Subtemat]


@dataclass(frozen=True)
class Series:
    """A curriculum slice: one or more tematy (output paths are ``<temat>/<subtemat>``)."""

    tematy: list[Temat]
    dzial: str | None = None  # optional grouping label; not part of paths, ignored by the pipeline

    @property
    def subtemat_count(self) -> int:
        return sum(len(t.subtematy) for t in self.tematy)
