#!/usr/bin/env python3
"""Block-preference loop driver (docs/block-preference-loop.md) — used by the /compare-blocks skill.

    compare_blocks.py status                                  golden count, rounds per block
    compare_blocks.py validate                                validate the committed state
    compare_blocks.py blocks <stem> <id>=<Title> ...          set the human-confirmed block list
    compare_blocks.py new-round <stem> <block>                create round dir with v1..v5 + seeds
    compare_blocks.py build <round-dir>                       gate variants, build comparison PDF
    compare_blocks.py record <round-dir> --winner X|none --why "..." [--borrow "..."]
    compare_blocks.py promote <round-id> --tags method,visual mark the round's winner golden

Every write goes through validation; nothing here ranks variants — the human is the only judge.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from mathpdf.blocks import variants as V  # noqa: E402
from mathpdf.blocks.record import (  # noqa: E402
    GOLDEN_TAGS,
    GOLDEN_TARGET,
    BlockStateError,
    load_state,
    round_id,
    save_json,
    validate_golden_registry,
    validate_preferences_log,
)

PREFS = ROOT / "state" / "block-preferences.json"
GOLDEN_DIR = ROOT / "golden_blocks"
GOLDEN = GOLDEN_DIR / "registry.json"
BUILD = ROOT / "build"


def _load() -> tuple[dict[str, Any], dict[str, Any]]:
    return load_state(PREFS, GOLDEN, repo_root=ROOT)


def _save(prefs: dict[str, Any], golden: dict[str, Any]) -> None:
    """Validate the would-be state first; write only if it is clean."""
    problems = validate_preferences_log(prefs, repo_root=ROOT)
    problems += validate_golden_registry(golden, rounds=prefs["rounds"], repo_root=ROOT)
    if problems:
        raise BlockStateError(problems)
    save_json(PREFS, prefs)
    save_json(GOLDEN, golden)


def _block_title(prefs: dict[str, Any], stem: str, block: str) -> str:
    for b in prefs["blocks"].get(stem, []):
        if b["id"] == block:
            return str(b["title"])
    raise SystemExit(f"block {block!r} is not in the confirmed list for {stem} — run `blocks` first")


def _parse_round_dir(rdir: Path) -> tuple[str, str, int]:
    rel = rdir.resolve().relative_to((BUILD / "compare").resolve()).parts
    if len(rel) != 4 or not rel[3].startswith("round-"):
        raise SystemExit(f"not a round dir (build/compare/<temat>/<subtemat>/<block>/round-N): {rdir}")
    return f"{rel[0]}/{rel[1]}", rel[2], int(rel[3].split("-")[1])


def cmd_status(_: argparse.Namespace) -> int:
    prefs, golden = _load()
    print(f"Golden blocks: {len(golden['golden'])} / target {GOLDEN_TARGET}")
    for g in golden["golden"]:
        print(f"  * {g['stem']} :: {g['title']}  [{', '.join(g['tags'])}]  ({g['path']})")
    for stem, blocks in prefs["blocks"].items():
        print(f"\n{stem}")
        for b in blocks:
            rounds = [r for r in prefs["rounds"] if r["stem"] == stem and r["block"] == b["id"]]
            last = rounds[-1] if rounds else None
            star = " ★ golden" if any(r["promoted_golden"] for r in rounds) else ""
            verdict = "" if last is None else f", last: {last['winner'] or 'none'} — {last['why']}"
            print(f"  - {b['id']}: {b['title']}  ({len(rounds)} round(s){verdict}){star}")
    return 0


def cmd_validate(_: argparse.Namespace) -> int:
    try:
        _load()
    except BlockStateError as exc:
        print(exc)
        return 1
    print("block-preference state: valid")
    return 0


def cmd_blocks(args: argparse.Namespace) -> int:
    prefs, golden = _load()
    items = []
    for spec in args.items:
        bid, sep, title = spec.partition("=")
        if not sep:
            raise SystemExit(f"expected <id>=<Title>, got {spec!r}")
        items.append({"id": bid.strip(), "title": title.strip()})
    used = {r["block"] for r in prefs["rounds"] if r["stem"] == args.stem}
    if missing := used - {i["id"] for i in items}:
        raise SystemExit(f"cannot drop blocks that already have rounds: {sorted(missing)}")
    prefs["blocks"][args.stem] = items
    _save(prefs, golden)
    print(f"{args.stem}: {len(items)} block(s) confirmed")
    return 0


def cmd_new_round(args: argparse.Namespace) -> int:
    prefs, _ = _load()
    _block_title(prefs, args.stem, args.block)
    rdir = V.create_round(BUILD, args.stem, args.block)
    print(rdir)
    return 0


def cmd_build(args: argparse.Namespace) -> int:
    prefs, _ = _load()
    rdir = Path(args.round_dir).resolve()
    stem, block, _no = _parse_round_dir(rdir)
    manifest = V.build_round(rdir, _block_title(prefs, stem, block))
    gates: dict[str, Any] = manifest["gates"]  # type: ignore[assignment]
    letters: dict[str, str] = manifest["letters"]  # type: ignore[assignment]
    for letter, v in letters.items():
        g = gates[v]
        print(f"  Wariant {letter}: {'ok' if g['ok'] else 'GATES FAILED'}")
        for p in g["problems"][:6]:
            print(f"      - {p}")
    print(f"Comparison PDF: {manifest['comparison_pdf']}  (compiled clean: {manifest['comparison_ok']})")
    return 0 if manifest["comparison_pdf"] else 1


def cmd_record(args: argparse.Namespace) -> int:
    prefs, golden = _load()
    rdir = Path(args.round_dir).resolve()
    stem, block, no = _parse_round_dir(rdir)
    manifest = json.loads((rdir / V.MANIFEST).read_text(encoding="utf-8"))
    letters: dict[str, str] = manifest["letters"]
    winner = None if args.winner.lower() == "none" else args.winner.upper()
    if winner is not None and winner not in letters:
        raise SystemExit(f"winner must be one of {list(letters)} or 'none'")
    rid = round_id(stem, block, no)
    if any(r["id"] == rid for r in prefs["rounds"]):
        raise SystemExit(f"round {rid} is already recorded")

    winner_path = None
    if winner is not None:
        src = rdir / letters[winner]
        dest = GOLDEN_DIR / "winners" / stem / f"{block}-r{no}.tex"
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src / V.FRAGMENT, dest)
        if (src / V.SIDECAR).is_file():
            shutil.copyfile(src / V.SIDECAR, dest.with_suffix(".answers.json"))
        winner_path = str(dest.relative_to(ROOT))

    prefs["rounds"].append({
        "id": rid, "date": dt.date.today().isoformat(), "stem": stem, "block": block, "round": no,
        "variants": [
            {"letter": letter, "variant": v,
             "seed": V.read_seed(rdir / v),
             "gates_ok": bool(manifest["gates"][v]["ok"])}
            for letter, v in letters.items()
        ],
        "winner": winner, "why": args.why, "borrow": args.borrow or "",
        "winner_path": winner_path, "promoted_golden": False,
    })
    _save(prefs, golden)
    print(f"recorded {rid}: winner {winner or 'none'}" + (f" -> {winner_path}" if winner_path else ""))
    return 0


def cmd_promote(args: argparse.Namespace) -> int:
    prefs, golden = _load()
    rnd = next((r for r in prefs["rounds"] if r["id"] == args.round_id), None)
    if rnd is None or rnd["winner"] is None:
        raise SystemExit(f"{args.round_id}: no such round with a winner")
    tags = [t.strip() for t in args.tags.split(",") if t.strip()]
    if not tags or not set(tags) <= set(GOLDEN_TAGS):
        raise SystemExit(f"--tags must be a subset of {list(GOLDEN_TAGS)}")
    gid = f"{rnd['stem']}--{rnd['block']}"
    dest = GOLDEN_DIR / rnd["stem"] / f"{rnd['block']}.tex"
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / rnd["winner_path"], dest)
    # One golden per block: a later, better round replaces the earlier golden.
    for r in prefs["rounds"]:
        if r["stem"] == rnd["stem"] and r["block"] == rnd["block"]:
            r["promoted_golden"] = r["id"] == rnd["id"]
    golden["golden"] = [g for g in golden["golden"] if g["id"] != gid]
    golden["golden"].append({
        "id": gid, "stem": rnd["stem"], "block": rnd["block"],
        "title": _block_title(prefs, rnd["stem"], rnd["block"]),
        "path": str(dest.relative_to(ROOT)), "tags": tags, "source_round": rnd["id"],
        "date": dt.date.today().isoformat(),
    })
    _save(prefs, golden)
    print(f"golden: {gid} ({len(golden['golden'])} / {GOLDEN_TARGET})")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd")
    sub.add_parser("status").set_defaults(fn=cmd_status)
    sub.add_parser("validate").set_defaults(fn=cmd_validate)
    p = sub.add_parser("blocks")
    p.add_argument("stem")
    p.add_argument("items", nargs="+")
    p.set_defaults(fn=cmd_blocks)
    p = sub.add_parser("new-round")
    p.add_argument("stem")
    p.add_argument("block")
    p.set_defaults(fn=cmd_new_round)
    p = sub.add_parser("build")
    p.add_argument("round_dir")
    p.set_defaults(fn=cmd_build)
    p = sub.add_parser("record")
    p.add_argument("round_dir")
    p.add_argument("--winner", required=True)
    p.add_argument("--why", required=True)
    p.add_argument("--borrow")
    p.set_defaults(fn=cmd_record)
    p = sub.add_parser("promote")
    p.add_argument("round_id")
    p.add_argument("--tags", required=True)
    p.set_defaults(fn=cmd_promote)
    args = parser.parse_args()
    fn = getattr(args, "fn", cmd_status)
    result: int = fn(args)
    return result


if __name__ == "__main__":
    raise SystemExit(main())
