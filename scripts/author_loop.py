#!/usr/bin/env python3
"""Helper for the `/author-loop` skill: next step, round budget, and artifact digest.

The skill spawns the maker and checker as fresh subagents; these subcommands give it
machine-checked answers instead of prose judgement.

Usage:
    python scripts/author_loop.py next <stem>      # JSON: {"action": ..., "reason": ..., "max_fix_rounds": 3}
    python scripts/author_loop.py digest <stem>    # sha256 of build/<stem>.tex + .answers.json

`<stem>` is the artifact path without extension, e.g.
`potegi-o-wykladniku-calkowitym/lokaty/detail/lokaty`; a bare `<temat>/<subtemat>` plus
`--edition detail|lite` (default detail) is expanded to it.
A stem that belongs to the curriculum (`input/*.json`) but has no register entry yet is a
`first_authoring` subtemat. Exit codes: 0 ok; 1 unknown stem or invalid register.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from mathpdf.qa.author_loop import MAX_FIX_ROUNDS, artifact_digest, next_step  # noqa: E402
from mathpdf.naming import EDITIONS, stem_for  # noqa: E402
from mathpdf.qa.subtemat_register import SubtematRegisterError, coverage, load_register  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Author/evaluate loop helper.")
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name in ("next", "digest"):
        p = sub.add_parser(name)
        p.add_argument("stem")
        p.add_argument("--edition", choices=EDITIONS, default="detail")
    p_next = sub.choices["next"]
    p_next.add_argument("--register", default="state/subtemat-register.json")
    args = parser.parse_args()

    stem = args.stem.removeprefix("build/").removesuffix(".tex")
    if stem.count("/") == 1:  # a bare <temat>/<subtemat>: expand to the edition's artifact stem
        stem = f"{stem}/{args.edition}/{stem.split('/')[1]}"
    if args.cmd == "digest":
        print(artifact_digest(ROOT, stem))
        return 0

    series_paths = sorted((ROOT / "input").glob("*.json"))
    register = Path(args.register)
    if not register.is_absolute():
        register = ROOT / register
    try:
        entries = load_register(register, series_paths=series_paths)
    except SubtematRegisterError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    entry = next((e for e in entries if e.stem == stem), None)
    if entry is None and not (ROOT / "build" / f"{stem}.tex").is_file():
        in_curriculum = any(stem_for(row.temat, row.subtemat, args.edition) == stem for row in coverage(entries, series_paths))
        if not in_curriculum:
            print(f"unknown stem: not in input/*.json, no register entry and no build/{stem}.tex", file=sys.stderr)
            return 1
    step = next_step(entry)
    print(json.dumps({"stem": stem, "action": step.action, "reason": step.reason,
                      "max_fix_rounds": MAX_FIX_ROUNDS}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
