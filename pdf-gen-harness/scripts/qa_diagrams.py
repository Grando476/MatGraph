#!/usr/bin/env python3
"""Tier 2 diagram-QA runner (content-QA — diagram layer).

Validates every component in the diagram registry (vendor/matgraph/registry.json) through its
reference sample: compile (lualatex) + structural + house-style checks + the golden-render guard.
Exits non-zero if any component fails. This is the automated form of the "unchanged render"
discipline that grows with the diagram library (docs/diagram-library.md).

Usage:
    python scripts/qa_diagrams.py [registry.json]     # defaults to vendor/matgraph/registry.json
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from mathpdf.qa import run_registry_qa  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Content-QA gate over registered diagram components.")
    parser.add_argument("registry", nargs="?", default="vendor/matgraph/registry.json")
    args = parser.parse_args()

    registry_path = ROOT / args.registry if not Path(args.registry).is_absolute() else Path(args.registry)
    reports = run_registry_qa(registry_path, repo_root=registry_path.parent)

    if not reports:
        print(f"No components registered in {args.registry}.")
        return 0

    all_passed = True
    for report in reports:
        print(report.render())
        print()
        all_passed = all_passed and report.passed

    return 0 if all_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
