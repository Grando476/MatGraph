#!/usr/bin/env python3
"""Subtemat progress reporter — what is authored, evaluated, and still to do.

Validates state/subtemat-register.json against the real input series, then prints every subtemat
of every series joined with its recorded progress (subtematy with no entry show as `not started`).
Exits non-zero only if the register itself is invalid.

Usage:
    python scripts/subtemat_register.py                 # all series in input/
    python scripts/subtemat_register.py --todo          # only what is not accepted
    python scripts/subtemat_register.py --series input/potegi_o_wykladniku_calkowitym.json
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from mathpdf.qa.subtemat_register import (  # noqa: E402
    Coverage,
    SubtematRegisterError,
    coverage,
    load_register,
)

MARKERS = {
    "not_started": "[ ]",
    "authored": "[~]",
    "changes_requested": "[c]",
    "evaluated_fail": "[!]",
    "evaluated_pass": "[?]",
    "accepted": "[x]",
}
LABELS = {
    "not_started": "not started",
    "authored": "authored — awaiting /evaluate",
    "changes_requested": "human requested changes — needs a fix round",
    "evaluated_fail": "evaluated: FAIL — needs a fix round",
    "evaluated_pass": "evaluated: PASS — awaiting your acceptance (/evaluate <stem> review)",
    "accepted": "ACCEPTED",
}
#: What a Develop/Author session should pick up next, in priority order.
UNFINISHED = ("changes_requested", "evaluated_fail", "authored", "evaluated_pass", "not_started")


def _stage(row: Coverage) -> str:
    """The register status, refined: a human change request on the current revision outranks it."""
    entry = row.entry
    if entry is not None and entry.status != "accepted" and entry.open_change_requests:
        return "changes_requested"
    return row.status


def _detail(row: Coverage) -> str:
    entry = row.entry
    if entry is None:
        return ""
    parts = [f"rev {entry.revision}", f"authored {entry.authored['date']}"]
    if entry.evaluation:
        parts.append(f"evaluated {entry.evaluation['date']} by {entry.evaluation['by']}")
    if entry.acceptance:
        parts.append(f"accepted {entry.acceptance['date']}")
    if entry.human_notes:
        parts.append(f"{len(entry.human_notes)} human note(s), {len(entry.open_change_requests)} open")
    return "  (" + ", ".join(parts) + ")"


def main() -> int:
    parser = argparse.ArgumentParser(description="Report subtemat authoring/evaluation progress.")
    parser.add_argument("--register", default="state/subtemat-register.json")
    parser.add_argument(
        "--series", action="append", help="limit to this series file (repeatable)"
    )
    parser.add_argument(
        "--todo", action="store_true", help="show only subtematy that are not accepted"
    )
    args = parser.parse_args()

    if args.series:
        series_paths = [ROOT / s if not Path(s).is_absolute() else Path(s) for s in args.series]
        missing = [str(p) for p in series_paths if not p.is_file()]
        if missing:
            print(f"no such series file(s): {', '.join(missing)}", file=sys.stderr)
            return 1
    else:
        series_paths = sorted((ROOT / "input").glob("*.json"))

    register_path = (
        Path(args.register) if Path(args.register).is_absolute() else ROOT / args.register
    )
    try:
        entries = load_register(register_path, series_paths=series_paths)
        rows = coverage(entries, series_paths)
    except SubtematRegisterError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    if not rows:
        print("No subtematy found in the selected input series.")
        return 0

    shown = [r for r in rows if not args.todo or _stage(r) != "accepted"]
    current: tuple[str, str] | None = None
    for row in shown:
        if (row.series, row.temat) != current:
            current = (row.series, row.temat)
            print(f"\n{row.temat}   [{row.series}]")
        print(f"  {MARKERS[_stage(row)]} {row.subtemat} — {LABELS[_stage(row)]}{_detail(row)}")

    counts = {status: sum(1 for r in rows if _stage(r) == status) for status in MARKERS}
    print(
        f"\n{len(rows)} subtematy: "
        f"{counts['accepted']} accepted, {counts['evaluated_pass']} passed (awaiting acceptance), "
        f"{counts['evaluated_fail'] + counts['changes_requested']} need a fix round, "
        f"{counts['authored']} awaiting evaluation, {counts['not_started']} not started."
    )
    lite = [r.lite for r in rows if r.lite is not None]
    print(
        f"Lite edition: {sum(1 for e in lite if e.status == 'accepted')} accepted, "
        f"{sum(1 for e in lite if e.status != 'accepted')} in progress, {len(rows) - len(lite)} not started."
    )
    for status in UNFINISHED:
        nxt = next((r for r in rows if _stage(r) == status), None)
        if nxt is not None:
            print(f"Next up ({LABELS[status]}): {nxt.subtemat}  [{nxt.series}]")
            break
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
