#!/usr/bin/env python3
"""Feature verification runner (harness feedback subsystem).

Reads state/feature_list.json and, for a given tier, runs each feature's `verification`
command. A feature marked `passing` MUST have a passing command (else it is a regression and we
exit non-zero). `active` features are reported informationally; `not_started`/`blocked` are
skipped.

Default tier is `engineering` (Tier 1). Use --tier content for Tier 2 feature commands.
See docs/testing-strategy.md.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FEATURE_LIST = ROOT / "state" / "feature_list.json"


def _env_with_venv() -> dict[str, str]:
    """Return an environment with the project venv on PATH, if it exists."""
    env = os.environ.copy()
    venv_bin = ROOT / ".venv" / "bin"
    if venv_bin.is_dir():
        env["PATH"] = f"{venv_bin}{os.pathsep}{env.get('PATH', '')}"
        env["VIRTUAL_ENV"] = str(ROOT / ".venv")
    return env


def _run(cmd: str) -> tuple[bool, str]:
    proc = subprocess.run(
        cmd, shell=True, cwd=ROOT, env=_env_with_venv(),
        capture_output=True, text=True, timeout=300,
    )
    ok = proc.returncode == 0
    output = (proc.stdout + proc.stderr).strip()
    return ok, output


def main() -> int:
    parser = argparse.ArgumentParser(description="Run feature verification commands for a tier.")
    parser.add_argument("--tier", default="engineering", choices=["engineering", "content"])
    args = parser.parse_args()

    if not FEATURE_LIST.is_file():
        print(f"feature list not found: {FEATURE_LIST}", file=sys.stderr)
        return 1

    features = json.loads(FEATURE_LIST.read_text())["features"]
    tier_features = [f for f in features if f.get("tier") == args.tier]

    print(f"== Verifying tier '{args.tier}' ({len(tier_features)} feature(s)) ==")
    regressions = 0
    for f in tier_features:
        fid, state = f["id"], f.get("state", "not_started")
        if state in ("not_started", "blocked"):
            print(f"  [skip] {fid} ({state}): {f['behavior']}")
            continue
        cmd = f.get("verification", "")
        if not cmd:
            print(f"  [warn] {fid}: no verification command")
            continue
        ok, output = _run(cmd)
        if ok:
            print(f"  [ok]   {fid} ({state}): {f['behavior']}")
        elif state == "passing":
            regressions += 1
            print(f"  [FAIL] {fid} marked 'passing' but verification failed: {f['behavior']}")
            print("         cmd:", cmd)
            if output:
                print("        ", output.replace("\n", "\n         "))
        else:  # active
            print(f"  [wip]  {fid} ({state}) not yet passing: {f['behavior']}")

    if regressions:
        print(f"\n{regressions} regression(s): features marked 'passing' failed verification.")
        return 1
    print("\nAll verified features pass.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
