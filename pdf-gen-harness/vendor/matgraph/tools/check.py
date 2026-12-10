#!/usr/bin/env python3
"""The library's own gate: everything a change must satisfy before it is merged (stdlib only).

1. VERSION is semantic and CHANGELOG.md has an entry for it.
2. registry.json is complete: every component has a summary, an environment, a signature for every
   command it provides, param rules, a reference sample that uses its environment, and a golden image
   whose sha256 matches the registry.
3. Every reference sample compiles with LuaLaTeX and renders page 1 byte-identical to its golden.
4. The kit builds, and its starter and examples compile inside it with its own build.sh.

Usage: python3 tools/check.py [--fast]     (--fast = steps 1-2 only, no TeX needed)    (or make check)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import build_kit
from common import ROOT, have_tools, render_first_page

REQUIRED = ("id", "summary", "provides", "signature", "param_rules", "reference", "golden")
problems: list[str] = []


def fail(msg: str) -> None:
    problems.append(msg)
    print(f"  [FAIL] {msg}")


def check_version() -> None:
    print("version and changelog")
    v = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    if not re.fullmatch(r"\d+\.\d+\.\d+", v):
        fail(f"VERSION {v!r} is not MAJOR.MINOR.PATCH")
    if f"## {v}" not in (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"):
        fail(f"CHANGELOG.md has no '## {v}' entry")


def check_registry() -> dict:
    print("registry")
    reg = json.loads((ROOT / "registry.json").read_text(encoding="utf-8"))
    ids = [c.get("id") for c in reg["components"]]
    if len(ids) != len(set(ids)):
        fail("duplicate component ids")
    for c in reg["components"]:
        cid = c.get("id", "?")
        for key in REQUIRED:
            if not c.get(key):
                fail(f"{cid}: missing '{key}'")
        if any(not c.get(k) for k in REQUIRED):
            continue
        env = c["provides"]["environment"]
        for cmd in [env, *c["provides"].get("commands", [])]:
            if cmd not in c["signature"]:
                fail(f"{cid}: '{cmd}' is provided but has no signature entry")
        sample = ROOT / c["reference"]
        if not sample.is_file():
            fail(f"{cid}: reference sample {c['reference']} not found")
        elif env not in sample.read_text(encoding="utf-8"):
            fail(f"{cid}: reference sample never uses environment '{env}'")
        golden = ROOT / c["golden"]["image"]
        if not golden.is_file():
            fail(f"{cid}: golden image {c['golden']['image']} not found")
        elif hashlib.sha256(golden.read_bytes()).hexdigest() != c["golden"].get("sha256"):
            fail(f"{cid}: golden image does not match the sha256 in the registry (run make goldens?)")
    return reg


def check_renders(reg: dict) -> None:
    print("reference samples compile and match their golden")
    for c in reg["components"]:
        try:
            data = render_first_page(ROOT / c["reference"])
        except RuntimeError as exc:
            fail(str(exc))
            continue
        if data != (ROOT / c["golden"]["image"]).read_bytes():
            fail(f"{c['id']}: render differs from the golden (intended? run make goldens and LOOK at the PNG)")


def check_kit() -> None:
    print("kit builds and compiles on its own")
    with tempfile.TemporaryDirectory(prefix="matgraph-kit-") as tmp:
        kit = Path(tmp) / "matgraph-kit"
        build_kit.build(kit)
        for tex in [kit / "starter.tex", *sorted((kit / "examples").glob("*.tex"))]:
            r = subprocess.run([str(kit / "build.sh"), str(tex)], capture_output=True, text=True)
            if r.returncode != 0:
                fail(f"kit: {tex.name} does not compile ({r.stderr.strip()})")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--fast", action="store_true", help="only version + registry checks (no TeX)")
    args = ap.parse_args()
    check_version()
    reg = check_registry()
    if not args.fast:
        if missing := have_tools():
            print(f"missing tools: {', '.join(missing)} (use --fast to skip TeX checks)", file=sys.stderr)
            return 2
        check_renders(reg)
        check_kit()
    print("FAILED" if problems else "OK: library gate passed")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
