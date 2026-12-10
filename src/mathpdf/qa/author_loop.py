"""Decision logic for the automated author -> evaluate loop (`/author-loop` skill).

The loop replaces the manual "start a fresh session, run /author-subtemat, start another fresh
session, run /evaluate" ping-pong for **fix rounds**. Independence of maker and checker is kept
structurally: each role runs as a *new* subagent that is given only the subtemat stem, never the
other role's reasoning (docs/loop-engineering.md § "Automated fix loop").

This module holds the parts that must not be left to prose: which step comes next for a register
entry, the round budget, and a content digest that proves the checker did not edit the artifact.
The orchestration itself (spawning the subagents) lives in `.claude/skills/author-loop/SKILL.md`.

The human stays in the loop where it matters: the orchestrator relays the author subagent's plan
for approval (first authoring) and asks for acceptance (an explicit yes, `/evaluate <stem> review`).
The orchestrator never writes or grades content, so it remains free to run that review itself.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path

from mathpdf.qa.subtemat_register import RegisterEntry

#: Fix rounds (author -> evaluate cycles) one `/author-loop` invocation may spend.
MAX_FIX_ROUNDS = 3

#: Actions `next_step` can return.
EVALUATE = "evaluate"  # authored, not yet graded: run the checker
FIX_ROUND = "fix_round"  # failed, or human change requests open: run the maker, then the checker
STOP_PASS = "stop_pass"  # evaluated PASS, nothing open: hand to the human for acceptance
STOP_ACCEPTED = "stop_accepted"  # the human already accepted: nothing to do
FIRST_AUTHORING = "first_authoring"  # no entry yet: plan phase (human approves), then write phase


@dataclass(frozen=True)
class Step:
    action: str
    reason: str


def next_step(entry: RegisterEntry | None) -> Step:
    """The next loop action for a register entry (``None`` = subtemat not started)."""
    if entry is None:
        return Step(
            FIRST_AUTHORING,
            "no register entry: author subagent plans, the human approves the plan, then it writes",
        )
    if entry.status == "accepted":
        return Step(STOP_ACCEPTED, "already accepted by the human")
    if entry.open_change_requests:
        return Step(
            FIX_ROUND,
            f"{len(entry.open_change_requests)} open human change request(s) on revision {entry.revision}",
        )
    if entry.status == "evaluated_fail":
        return Step(FIX_ROUND, f"revision {entry.revision} evaluated FAIL")
    if entry.status == "evaluated_pass":
        return Step(
            STOP_PASS,
            f"revision {entry.revision} evaluated PASS: awaiting the human (/evaluate <stem> review)",
        )
    return Step(EVALUATE, f"revision {entry.revision} authored, not yet evaluated")


def artifact_paths(root: Path, stem: str) -> list[Path]:
    """The files the checker must never modify: the document source and its answers sidecar."""
    base = root / "build" / stem
    return [base.with_suffix(".tex"), base.with_suffix(".answers.json")]


def artifact_digest(root: Path, stem: str) -> str:
    """SHA-256 over the `.tex` and the answers sidecar (missing file is part of the digest)."""
    h = hashlib.sha256()
    for path in artifact_paths(root, stem):
        h.update(path.name.encode("utf-8") + b"\0")
        h.update(path.read_bytes() if path.is_file() else b"<missing>")
        h.update(b"\0")
    return h.hexdigest()
