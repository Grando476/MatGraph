#!/usr/bin/env python3
"""Tier 1 input-series validator (harness feedback subsystem).

Validates an input series JSON (syntax + schema) and reports the result. Exits non-zero on any
invalid input so it can gate the pipeline. See docs/requirements.md §2.

Usage:
    python scripts/validate_input.py [path]   # defaults to input/potegi_o_wykladniku_calkowitym.json
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from mathpdf.input import SeriesValidationError, load_series  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate an input series JSON file.")
    parser.add_argument("path", nargs="?", default="input/potegi_o_wykladniku_calkowitym.json")
    args = parser.parse_args()

    target = Path(args.path)
    if not target.is_absolute():
        target = ROOT / target

    try:
        series = load_series(target)
    except SeriesValidationError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    print(
        f"OK: {len(series.tematy)} tematy, {series.subtemat_count} subtematy"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
