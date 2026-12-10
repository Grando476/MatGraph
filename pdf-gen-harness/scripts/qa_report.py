#!/usr/bin/env python3
"""Tier 2 content-QA runner (harness feedback subsystem).

Runs the machine-checkable content-QA layers over one or more LaTeX artifacts and prints a
report. Exits non-zero if any artifact fails. The pedagogical-quality (rubric) layer is a
separate, independent step (see state/evaluator-rubric.md) and is not run here.

Usage:
    python scripts/qa_report.py [tex_path ...]     # defaults to samples/sample.tex
    python scripts/qa_report.py --no-compile ...   # structural checks only (skip pdflatex)
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from mathpdf.qa import run_content_qa  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Content-QA gate over generated LaTeX artifacts.")
    parser.add_argument("tex", nargs="*", default=["samples/sample.tex"])
    parser.add_argument("--no-compile", action="store_true", help="skip pdflatex compilation")
    parser.add_argument("--max-boxes", type=int, default=0)
    parser.add_argument("--allow-undefined-refs", action="store_true")
    args = parser.parse_args()

    all_passed = True
    for tex in args.tex:
        report = run_content_qa(
            ROOT / tex if not Path(tex).is_absolute() else Path(tex),
            compile_pdf=not args.no_compile,
            max_boxes=args.max_boxes,
            allow_undefined_refs=args.allow_undefined_refs,
        )
        print(report.render())
        print()
        all_passed = all_passed and report.passed

    return 0 if all_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
