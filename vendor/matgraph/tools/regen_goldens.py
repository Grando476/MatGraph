#!/usr/bin/env python3
"""Regenerate the golden PNGs after an INTENTIONAL change to the class or diagram package.

For every component in registry.json: render its reference sample (tools/common.py), write the PNG
to the component's golden image and record the new sha256 in the registry. LOOK AT EVERY CHANGED
PNG before committing: this script blesses whatever the library renders today.

Usage: python3 tools/regen_goldens.py [--dry-run]     (or make goldens)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys

from common import ROOT, have_tools, render_first_page


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dry-run", action="store_true", help="only report which goldens would change")
    args = ap.parse_args()
    if missing := have_tools():
        print(f"missing tools: {', '.join(missing)}", file=sys.stderr)
        return 2
    path = ROOT / "registry.json"
    registry = json.loads(path.read_text(encoding="utf-8"))
    failed = False
    for c in registry["components"]:
        g = c["golden"]
        try:
            data = render_first_page(ROOT / c["reference"])
        except RuntimeError as exc:
            print(f"[FAIL] {c['id']}: {exc}")
            failed = True
            continue
        digest = hashlib.sha256(data).hexdigest()
        changed = digest != g.get("sha256")
        print(f"[{'new ' if changed else 'same'}] {c['id']}: {g['image']}")
        if changed and not args.dry_run:
            (ROOT / g["image"]).write_bytes(data)
            g["sha256"] = digest
    if not args.dry_run:
        path.write_text(json.dumps(registry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
