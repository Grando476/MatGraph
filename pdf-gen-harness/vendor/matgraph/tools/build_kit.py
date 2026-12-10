#!/usr/bin/env python3
"""Assemble the self-contained MatGraph kit (for people who only *use* the library) into dist/.

The hand-written parts live in ``kit/`` and ``build.sh``; everything about the diagrams
(DIAGRAMS.md, registry.json, examples/) is generated from ``registry.json`` and
``samples/diagrams/`` so the kit can never drift from the library.

Usage: ``python3 tools/build_kit.py [--out DIR] [--zip]``  (or ``make kit``)
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "registry.json"
TEMPLATES = ROOT / "kit"
FIRST_SENTENCE_RE = re.compile(r"(?<!e\.g)(?<!i\.e)\.\s")
PLOT_RE = re.compile(r"\\begin\{plot\}.*?\\end\{plot\}", re.DOTALL)


def version() -> str:
    return (ROOT / "VERSION").read_text(encoding="utf-8").strip()


def first_snippet(sample: Path) -> str:
    """The first complete ``plot`` card of a reference sample (a working, copy-paste snippet)."""
    m = PLOT_RE.search(sample.read_text(encoding="utf-8"))
    if not m:
        raise ValueError(f"{sample}: no plot card found")
    return m.group(0)


def render_diagrams_md(registry: dict[str, Any]) -> str:
    out = [
        "# Diagram reference",
        "",
        f"MatGraph library version {version()}. Generated from `registry.json`. Every diagram goes inside a",
        "`plot` card; copy the snippet, change the numbers. Commands must be called with exactly the",
        "arguments shown.",
        "",
        "| Diagram | Environment | Use it for |",
        "|---|---|---|",
    ]
    for c in registry["components"]:
        short = FIRST_SENTENCE_RE.split(c["summary"])[0].rstrip(".")
        out.append(f"| [{c['id']}](#{c['id']}) | `{c['provides']['environment']}` | {short} |")
    for c in registry["components"]:
        sample = ROOT / c["reference"]
        out += ["", f"## {c['id']}", "", c["summary"], ""]
        out += [f"![{c['id']}](examples/{sample.stem}.png)", ""]
        out += ["### Commands", "", "| Command | Arguments and meaning |", "|---|---|"]
        for name, sig in c["signature"].items():
            esc = sig.replace("|", "\\|")
            out.append(f"| `{name}` | {esc} |")
        out += ["", "### Parameter rules", ""]
        out += [f"- **{k}**: {v}" for k, v in c["param_rules"].items()]
        out += ["", "### Example", "", "```latex", first_snippet(sample), "```", ""]
        out += [f"More variants: `examples/{sample.name}`.", ""]
        if c.get("used_by"):
            out += ["Typical uses:", ""] + [f"- {u}" for u in c["used_by"]] + [""]
    return "\n".join(out).rstrip() + "\n"


def build(out: Path) -> list[str]:
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    if out.exists():
        shutil.rmtree(out)
    (out / "examples").mkdir(parents=True)
    for name in ("matgraph.cls", "matgraph-diagrams.sty", "build.sh", "VERSION", "CHANGELOG.md", "registry.json"):
        shutil.copy2(ROOT / name, out / name)
    shutil.copytree(ROOT / "fonts", out / "fonts")
    for src in sorted(TEMPLATES.iterdir()):
        shutil.copy2(src, out / src.name)
    examples = []
    for c in registry["components"]:
        sample = ROOT / c["reference"]
        for f in (sample, sample.with_suffix(".png")):
            shutil.copy2(f, out / "examples" / f.name)
        examples.append(sample.name)
    (out / "DIAGRAMS.md").write_text(render_diagrams_md(registry), encoding="utf-8")
    return examples


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=ROOT / "dist/matgraph-kit")
    ap.add_argument("--zip", action="store_true", help="also write <out>-<version>.zip")
    args = ap.parse_args()
    examples = build(args.out)
    print(f"kit {version()} written to {args.out} ({len(examples)} diagram examples)")
    if args.zip:
        archive = shutil.make_archive(f"{args.out}-{version()}", "zip", args.out.parent, args.out.name)
        print(f"zip: {archive}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
