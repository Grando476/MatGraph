#!/usr/bin/env python3
"""Diagram-requests queue lister (author→developer demand channel).

Validates state/diagram-requests.json against the diagram registry and prints the queue, open
requests first (a Develop session's work items — see docs/diagram-library.md). Exits non-zero
only if the queue itself is invalid.

Usage:
    python scripts/diagram_requests.py [requests.json]   # defaults to state/diagram-requests.json
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from mathpdf.qa.diagram_requests import DiagramRequestsError, load_requests  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="List the diagram-component request queue.")
    parser.add_argument("requests", nargs="?", default="state/diagram-requests.json")
    args = parser.parse_args()

    path = Path(args.requests) if Path(args.requests).is_absolute() else ROOT / args.requests
    try:
        requests = load_requests(path, registry_path=ROOT / "vendor" / "matgraph" / "registry.json")
    except DiagramRequestsError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    open_requests = [r for r in requests if r.status == "open"]
    closed = [r for r in requests if r.status != "open"]

    if not requests:
        print("Diagram-request queue is empty.")
        return 0

    print(f"Diagram requests: {len(open_requests)} open, {len(closed)} closed.")
    for r in open_requests:
        print(f"\n[OPEN] {r.id} ({r.date}) — {r.title}")
        print(f"  requested by: {r.requested_by}")
        print(f"  needs:        {r.needs}")
        print(f"  example:      {r.example}")
        if r.suggested_params:
            print(f"  suggestion:   {r.suggested_params}")
    for r in closed:
        resolution = r.resolution or {}
        detail = resolution.get("component") or resolution.get("reason") or ""
        print(f"[{r.status.upper()}] {r.id} — {r.title} → {detail}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
