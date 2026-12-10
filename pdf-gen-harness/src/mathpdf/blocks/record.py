"""Validated state of the block-preference loop (docs/block-preference-loop.md).

Two committed files, both machine-written by the ``/compare-blocks`` skill via
``scripts/compare_blocks.py`` and checked by ``make check``:

- ``state/block-preferences.json`` — per-subtemat **block lists** (confirmed by the human) and the
  log of **rounds**: which variant the human picked and *why*. A round with ``winner: null`` is a
  "none of them — regenerate" verdict; its ``why`` is the note for the next round.
- ``golden_blocks/registry.json`` — blocks the human explicitly promoted to **golden** (target
  5–8). Each points at a committed ``.tex`` fragment and at the round it won.

The human is the only judge: the files record the human's choices, never an agent's ranking.
Variant sources stay under the gitignored ``build/compare/``; only the winner is copied into
``golden_blocks/winners/`` (and, once promoted, into ``golden_blocks/``).
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from mathpdf.blocks.variants import LETTERS

GOLDEN_TARGET = 8
GOLDEN_TAGS = ("theory", "method", "worked-example", "visual")
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
_STEM_RE = re.compile(r"^[a-z0-9-]+/[a-z0-9-]+$")


class BlockStateError(Exception):
    def __init__(self, problems: list[str], *, path: str | None = None) -> None:
        self.problems = problems
        location = f" ({path})" if path else ""
        super().__init__(f"Invalid block-preference state{location}:\n" + "\n".join(f"  - {p}" for p in problems))


def round_id(stem: str, block: str, round_no: int) -> str:
    return f"{stem}--{block}--r{round_no}"


def _str(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate_preferences_log(data: object, *, repo_root: Path) -> list[str]:
    """Problems in ``state/block-preferences.json`` (empty == valid)."""
    if not isinstance(data, dict):
        return ["top level must be an object with 'blocks' and 'rounds'"]
    problems: list[str] = []
    blocks = data.get("blocks")
    known: dict[str, set[str]] = {}
    if not isinstance(blocks, dict):
        problems.append("blocks: must be an object {stem: [{id, title}]}")
        blocks = {}
    for stem, items in blocks.items():
        if not _STEM_RE.match(stem):
            problems.append(f"blocks[{stem!r}]: stem must be '<temat-slug>/<subtemat-slug>'")
        if not isinstance(items, list) or not items:
            problems.append(f"blocks[{stem!r}]: must be a non-empty list")
            continue
        ids = [b.get("id") if isinstance(b, dict) else None for b in items]
        for i, b in enumerate(items):
            if not isinstance(b, dict) or not _SLUG_RE.match(str(b.get("id", ""))) or not _str(b.get("title")):
                problems.append(f"blocks[{stem!r}][{i}]: needs a slug 'id' and a non-empty 'title'")
        if len(set(ids)) != len(ids):
            problems.append(f"blocks[{stem!r}]: duplicate block ids")
        known[stem] = {str(i) for i in ids}

    rounds = data.get("rounds")
    if not isinstance(rounds, list):
        return [*problems, "rounds: must be a list"]
    seen: set[str] = set()
    for i, r in enumerate(rounds):
        where = f"rounds[{i}]"
        if not isinstance(r, dict):
            problems.append(f"{where}: must be an object")
            continue
        stem, block, no = r.get("stem"), r.get("block"), r.get("round")
        if stem not in known or block not in known.get(str(stem), set()):
            problems.append(f"{where}: block {stem}/{block} is not in the confirmed block list")
        if not isinstance(no, int) or no < 1:
            problems.append(f"{where}: round must be a positive integer")
        elif r.get("id") != round_id(str(stem), str(block), no):
            problems.append(f"{where}: id must be {round_id(str(stem), str(block), no)!r}")
        if r.get("id") in seen:
            problems.append(f"{where}: duplicate id {r.get('id')!r}")
        seen.add(str(r.get("id")))
        if not _DATE_RE.match(str(r.get("date", ""))):
            problems.append(f"{where}: date must be YYYY-MM-DD")
        variants = r.get("variants")
        letters = []
        if not isinstance(variants, list) or not variants:
            problems.append(f"{where}: variants must be a non-empty list")
        else:
            for j, v in enumerate(variants):
                ok = (isinstance(v, dict) and v.get("letter") in set(LETTERS) and _str(v.get("variant"))
                      and _str(v.get("seed")) and isinstance(v.get("gates_ok"), bool))
                if not ok:
                    problems.append(f"{where}.variants[{j}]: needs letter (A-E), variant, seed, gates_ok")
                else:
                    letters.append(v["letter"])
        if not _str(r.get("why")):
            problems.append(f"{where}: 'why' is required — the human's reason is the signal")
        winner = r.get("winner")
        if winner is None:
            if r.get("winner_path") is not None or r.get("promoted_golden"):
                problems.append(f"{where}: a round with no winner has no winner_path and is not golden")
        else:
            if winner not in letters:
                problems.append(f"{where}: winner {winner!r} is not one of the shown letters {letters}")
            wpath = r.get("winner_path")
            if not _str(wpath) or not (repo_root / str(wpath)).is_file():
                problems.append(f"{where}: winner_path must point at the committed winning fragment")
        if not isinstance(r.get("promoted_golden"), bool):
            problems.append(f"{where}: promoted_golden must be true/false")
    return problems


def validate_golden_registry(data: object, *, rounds: list[dict[str, Any]], repo_root: Path) -> list[str]:
    """Problems in ``golden_blocks/registry.json`` (empty == valid)."""
    if not isinstance(data, dict) or not isinstance(data.get("golden"), list):
        return ["top level must be an object with a 'golden' list"]
    by_id = {r.get("id"): r for r in rounds}
    problems: list[str] = []
    ids: set[str] = set()
    for i, g in enumerate(data["golden"]):
        where = f"golden[{i}]"
        if not isinstance(g, dict):
            problems.append(f"{where}: must be an object")
            continue
        if g.get("id") in ids:
            problems.append(f"{where}: duplicate id {g.get('id')!r}")
        ids.add(str(g.get("id")))
        for key in ("id", "stem", "block", "title", "path", "source_round"):
            if not _str(g.get(key)):
                problems.append(f"{where}: missing {key!r}")
        if not (repo_root / str(g.get("path", ""))).is_file():
            problems.append(f"{where}: path {g.get('path')!r} does not exist")
        tags = g.get("tags")
        if not isinstance(tags, list) or not tags or not set(tags) <= set(GOLDEN_TAGS):
            problems.append(f"{where}: tags must be a non-empty subset of {list(GOLDEN_TAGS)}")
        if not _DATE_RE.match(str(g.get("date", ""))):
            problems.append(f"{where}: date must be YYYY-MM-DD")
        source = by_id.get(g.get("source_round"))
        if source is None:
            problems.append(f"{where}: source_round {g.get('source_round')!r} is not a recorded round")
        elif source.get("winner") is None or not source.get("promoted_golden"):
            problems.append(f"{where}: source round must have a winner and promoted_golden: true")
    promoted = {r.get("id") for r in rounds if r.get("promoted_golden")}
    missing = promoted - {g.get("source_round") for g in data["golden"] if isinstance(g, dict)}
    if missing:
        problems.append(f"rounds marked promoted_golden with no golden entry: {sorted(map(str, missing))}")
    return problems


def load_state(prefs_path: Path, golden_path: Path, *, repo_root: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    """Load + validate both files; raise :class:`BlockStateError` listing every problem."""
    prefs = json.loads(prefs_path.read_text(encoding="utf-8"))
    golden = json.loads(golden_path.read_text(encoding="utf-8"))
    problems = validate_preferences_log(prefs, repo_root=repo_root)
    rounds = prefs.get("rounds", []) if isinstance(prefs, dict) else []
    problems += validate_golden_registry(golden, rounds=rounds if isinstance(rounds, list) else [],
                                         repo_root=repo_root)
    if problems:
        raise BlockStateError(problems, path=f"{prefs_path}, {golden_path}")
    return prefs, golden


def save_json(path: Path, data: dict[str, Any]) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
