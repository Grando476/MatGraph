#!/usr/bin/env python3
"""Tier 2 answer-verification runner (content-QA — answers-sidecar layer).

Re-derives every ``answer_check`` in the given answers sidecar(s) with SymPy
(docs/authoring-workflow.md — sidecar contract). Directories are scanned recursively for
``*.answers.json``. Exits non-zero if any sidecar is schema-invalid or any check fails;
``unverifiable`` entries are surfaced as WARN for the human but do not fail the gate.

Usage:
    python scripts/verify_answers.py [path ...]   # files or directories; defaults to samples/answers
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from mathpdf.qa import verify_answers_file  # noqa: E402


def collect_sidecars(paths: list[str]) -> list[Path]:
    sidecars: list[Path] = []
    for raw in paths:
        target = Path(raw) if Path(raw).is_absolute() else ROOT / raw
        if target.is_dir():
            sidecars.extend(sorted(target.rglob("*.answers.json")))
        else:
            sidecars.append(target)
    return sidecars


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Re-derive answers-sidecar checks with SymPy (content-QA gate)."
    )
    parser.add_argument("paths", nargs="*", default=["samples/answers"])
    args = parser.parse_args()

    sidecars = collect_sidecars(args.paths)
    if not sidecars:
        print(f"No *.answers.json sidecars found under: {', '.join(args.paths)}")
        return 0

    all_passed = True
    for sidecar in sidecars:
        report = verify_answers_file(sidecar)
        print(report.render())
        print()
        all_passed = all_passed and report.passed

    return 0 if all_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
