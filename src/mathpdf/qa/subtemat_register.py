"""Subtemat progress register — the system-of-record for *content* progress.

`state/feature_list.json` tracks what the **harness** has built; this register tracks how far each
**subtemat** has travelled through the authoring workflow (docs/authoring-workflow.md):

    (absent)  ──/author-subtemat──▶  authored  ──/evaluate──▶  evaluated_pass ──human──▶ accepted
                                        ▲                  └─▶  evaluated_fail
                                        └───── fix round (revision + 1) ─────┘

The human's voice is recorded too (``human_notes``): steering *decisions* made while authoring,
and *change requests* / *feedback* captured by the ``/evaluate`` human-review step. A change
request stays **open** until a fix round bumps the revision; ``accepted`` is set only by an
explicit human decision, only after a PASS, and only with no open change requests.

Only work that actually happened is recorded: a subtemat with no entry is *not started*, derived
by diffing the register against the input series rather than pre-populated. That keeps the file
honest — it can never claim progress that was not made, and coverage is computed from the real
curriculum in `input/*.json`.

Validation mirrors the diagram-requests queue: path-tagged problems, unique entries, and a
cross-check against the true source (here the input series) so a stale or invented entry cannot
sit in the file unnoticed. The build-path `stem` is *derived* via `mathpdf.naming`, not trusted,
which makes the output-naming contract machine-enforced for the first time.

Note: evaluation reports live next to the artifact under `build/`, which is gitignored — the
register stores the report *path*, and existence is deliberately not asserted (a fresh clone has
no `build/`).
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from mathpdf.input import SeriesValidationError, load_series
from mathpdf.naming import EDITIONS, stem_for

#: Content lifecycle states. `authored` = maker done + machine gates green, awaiting the
#: independent checker; `evaluated_*` = the checker's overall verdict (rubric, all dimensions).
STATUSES = ("authored", "evaluated_pass", "evaluated_fail", "accepted")
#: Statuses that carry an evaluation block, and the verdict each requires. `accepted` is a PASS
#: that the human has signed off.
_EVALUATED = {"evaluated_pass": "pass", "evaluated_fail": "fail", "accepted": "pass"}
NOTE_SOURCES = ("author-session", "evaluation-session")
NOTE_KINDS = ("decision", "change_request", "feedback")
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class SubtematRegisterError(Exception):
    """Raised when the subtemat register is syntactically or structurally invalid."""

    def __init__(self, problems: list[str], *, path: str | None = None) -> None:
        self.problems = problems
        self.path = path
        location = f" ({path})" if path else ""
        detail = "\n".join(f"  - {p}" for p in problems)
        super().__init__(f"Invalid subtemat register{location}:\n{detail}")


@dataclass(frozen=True)
class RegisterEntry:
    """One subtemat's recorded progress."""

    series: str
    temat: str
    subtemat: str
    stem: str
    status: str
    revision: int
    authored: dict[str, Any]
    evaluation: dict[str, Any] | None
    human_notes: list[dict[str, Any]]
    acceptance: dict[str, Any] | None

    @property
    def edition(self) -> str:
        """'detail' or 'lite', the third segment of the stem."""
        parts = self.stem.split("/")
        return parts[2] if len(parts) == 4 else "detail"

    @property
    def verdict(self) -> str | None:
        """'pass' / 'fail' once evaluated, else None (still awaiting the checker)."""
        return _EVALUATED.get(self.status)

    @property
    def open_change_requests(self) -> list[dict[str, Any]]:
        """Human change requests written against the current revision (a fix round closes them)."""
        return _open_change_requests(self.human_notes, self.revision)


@dataclass(frozen=True)
class Coverage:
    """One curriculum subtemat joined with its register entry (absent == not started)."""

    series: str
    temat: str
    subtemat: str
    entry: RegisterEntry | None
    lite: RegisterEntry | None = None

    @property
    def status(self) -> str:
        return self.entry.status if self.entry else "not_started"


def _is_nonempty_str(value: object) -> bool:
    return isinstance(value, str) and value.strip() != ""


def _open_change_requests(notes: list[dict[str, Any]], revision: int) -> list[dict[str, Any]]:
    return [n for n in notes if n.get("kind") == "change_request" and n.get("revision") == revision]


def _validate_notes(notes: object, path: str, entry_revision: int) -> list[str]:
    if not isinstance(notes, list):
        return [f"{path}: expected an array of notes"]
    problems: list[str] = []
    for i, note in enumerate(notes):
        npath = f"{path}[{i}]"
        if not isinstance(note, dict):
            problems.append(f"{npath}: expected an object")
            continue
        problems.extend(_validate_stage(note, npath, require_by=False))
        if note.get("source") not in NOTE_SOURCES:
            problems.append(f"{npath}.source: expected one of {list(NOTE_SOURCES)}, got {note.get('source')!r}")
        if note.get("kind") not in NOTE_KINDS:
            problems.append(f"{npath}.kind: expected one of {list(NOTE_KINDS)}, got {note.get('kind')!r}")
        rev = note.get("revision")
        if not isinstance(rev, int) or isinstance(rev, bool) or not 1 <= rev <= entry_revision:
            problems.append(f"{npath}.revision: expected an integer in 1..{entry_revision}, got {rev!r}")
        if not _is_nonempty_str(note.get("note")):
            problems.append(f"{npath}.note: expected a non-empty string (the human's words)")
    return problems


def _validate_stage(stage: object, path: str, *, require_by: bool) -> list[str]:
    if not isinstance(stage, dict):
        return [f"{path}: expected an object"]
    problems: list[str] = []
    date = stage.get("date")
    if not _is_nonempty_str(date):
        problems.append(f"{path}.date: expected a non-empty string")
    elif not _DATE_RE.match(str(date)):
        problems.append(f"{path}.date: expected YYYY-MM-DD, got {date!r}")
    if require_by and not _is_nonempty_str(stage.get("by")):
        problems.append(f"{path}.by: expected a non-empty string (who did the work)")
    return problems


def _validate_entry(item: object, path: str, curriculum: dict[str, set[tuple[str, str]]]) -> list[str]:
    if not isinstance(item, dict):
        return [f"{path}: expected an object"]
    problems: list[str] = []
    for name in ("series", "temat", "subtemat", "stem"):
        if not _is_nonempty_str(item.get(name)):
            problems.append(f"{path}.{name}: expected a non-empty string")

    revision = item.get("revision", 1)
    if not isinstance(revision, int) or isinstance(revision, bool) or revision < 1:
        problems.append(f"{path}.revision: expected an integer >= 1, got {revision!r}")

    # The build path is derived from the contract, never trusted as typed.
    if all(_is_nonempty_str(item.get(n)) for n in ("temat", "subtemat", "stem")):
        edition = item.get("edition", "detail")
        if edition not in EDITIONS:
            problems.append(f"{path}.edition: expected one of {EDITIONS}, got {edition!r}")
            edition = "detail"
        expected = stem_for(item["temat"], item["subtemat"], edition)
        if item["stem"] != expected:
            problems.append(
                f"{path}.stem: expected {expected!r} per the output-naming contract "
                f"(docs/authoring-workflow.md), got {item['stem']!r}"
            )

    # Cross-check against the real curriculum: no entry for a subtemat that does not exist.
    series = item.get("series")
    if _is_nonempty_str(series):
        if series not in curriculum:
            problems.append(
                f"{path}.series: {series!r} is not a known input series "
                f"(known: {sorted(curriculum)})"
            )
        elif all(_is_nonempty_str(item.get(n)) for n in ("temat", "subtemat")):
            if (item["temat"], item["subtemat"]) not in curriculum[series]:
                problems.append(
                    f"{path}: temat {item['temat']!r} / subtemat {item['subtemat']!r} "
                    f"is not in {series}"
                )

    problems.extend(_validate_stage(item.get("authored"), f"{path}.authored", require_by=True))

    notes = item.get("human_notes", [])
    problems.extend(
        _validate_notes(notes, f"{path}.human_notes", revision if isinstance(revision, int) else 1)
    )

    status = item.get("status")
    if status not in STATUSES:
        problems.append(f"{path}.status: expected one of {list(STATUSES)}, got {status!r}")
        return problems

    evaluation = item.get("evaluation")
    acceptance = item.get("acceptance")
    if status != "accepted" and acceptance is not None:
        problems.append(f"{path}.acceptance: only an 'accepted' entry may carry an acceptance")
    if status == "authored":
        if evaluation is not None:
            problems.append(
                f"{path}.evaluation: an 'authored' entry must not carry an evaluation "
                f"(set status to evaluated_pass/evaluated_fail instead)"
            )
        return problems

    if not isinstance(evaluation, dict):
        problems.append(f"{path}.evaluation: required object for status {status!r}")
        return problems
    problems.extend(_validate_stage(evaluation, f"{path}.evaluation", require_by=True))
    verdict = evaluation.get("verdict")
    if verdict != _EVALUATED[status]:
        problems.append(
            f"{path}.evaluation.verdict: expected {_EVALUATED[status]!r} for status "
            f"{status!r}, got {verdict!r}"
        )
    if not _is_nonempty_str(evaluation.get("report")):
        problems.append(f"{path}.evaluation.report: expected the <stem>.evaluation.md path")
    # Maker/checker separation (CLAUDE.md constraint 5) — visible in the record itself.
    authored_by = item.get("authored", {}).get("by") if isinstance(item.get("authored"), dict) else None
    if _is_nonempty_str(authored_by) and evaluation.get("by") == authored_by:
        problems.append(
            f"{path}.evaluation.by: the evaluator must not be the author ({authored_by!r}) — "
            f"the maker never grades its own content"
        )

    if status == "accepted":
        # Human sign-off: an explicit act after a PASS, blocked by unresolved change requests.
        if not isinstance(acceptance, dict):
            problems.append(f"{path}.acceptance: required object for status 'accepted'")
        else:
            problems.extend(_validate_stage(acceptance, f"{path}.acceptance", require_by=True))
        if isinstance(notes, list) and isinstance(revision, int):
            open_requests = _open_change_requests([n for n in notes if isinstance(n, dict)], revision)
            if open_requests:
                problems.append(
                    f"{path}.status: cannot be 'accepted' with {len(open_requests)} open human "
                    f"change request(s) on revision {revision} — run a fix round first"
                )
    return problems


def curriculum_index(series_paths: list[Path]) -> dict[str, set[tuple[str, str]]]:
    """Map each series file (repo-relative posix path) to its {(temat, subtemat)} pairs."""
    index: dict[str, set[tuple[str, str]]] = {}
    for path in series_paths:
        series = load_series(path)
        key = _series_key(path)
        index[key] = {(t.nazwa, s.nazwa) for t in series.tematy for s in t.subtematy}
    return index


def _series_key(path: Path) -> str:
    return f"input/{path.name}"


def validate_register(data: object, *, curriculum: dict[str, set[tuple[str, str]]]) -> list[str]:
    """Structural validation of a parsed register. Returns problems (empty == valid)."""
    if not isinstance(data, dict):
        return ["root: expected a JSON object"]
    entries = data.get("entries")
    if not isinstance(entries, list):
        return ["entries: expected an array (may be empty)"]
    problems: list[str] = []
    seen: set[str] = set()
    for i, item in enumerate(entries):
        path = f"entries[{i}]"
        problems.extend(_validate_entry(item, path, curriculum))
        if isinstance(item, dict) and _is_nonempty_str(item.get("stem")):
            if item["stem"] in seen:
                problems.append(f"{path}.stem: duplicate entry for {item['stem']!r}")
            seen.add(item["stem"])
    return problems


def load_register(path: str | Path, *, series_paths: list[Path]) -> list[RegisterEntry]:
    """Load and validate the register against the real input series.

    Raises SubtematRegisterError with path-tagged messages on any problem.
    """
    path = Path(path)
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise SubtematRegisterError([f"cannot read file: {exc}"], path=str(path)) from exc
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise SubtematRegisterError(
            [f"invalid JSON: {exc.msg} (line {exc.lineno}, column {exc.colno})"], path=str(path)
        ) from exc

    try:
        curriculum = curriculum_index(series_paths)
    except SeriesValidationError as exc:
        raise SubtematRegisterError(
            [f"cannot index the curriculum: {exc}"], path=str(path)
        ) from exc

    problems = validate_register(data, curriculum=curriculum)
    if problems:
        raise SubtematRegisterError(problems, path=str(path))

    return [
        RegisterEntry(
            series=e["series"],
            temat=e["temat"],
            subtemat=e["subtemat"],
            stem=e["stem"],
            status=e["status"],
            revision=e.get("revision", 1),
            authored=e["authored"],
            evaluation=e.get("evaluation"),
            human_notes=e.get("human_notes", []),
            acceptance=e.get("acceptance"),
        )
        for e in data["entries"]
    ]


def coverage(entries: list[RegisterEntry], series_paths: list[Path]) -> list[Coverage]:
    """Join the whole curriculum with the register, in curriculum order.

    Every subtemat of every input series appears exactly once; those with no register entry are
    reported as `not_started`.
    """
    by_key = {(e.series, e.temat, e.subtemat): e for e in entries if e.edition == "detail"}
    lite_key = {(e.series, e.temat, e.subtemat): e for e in entries if e.edition == "lite"}
    rows: list[Coverage] = []
    for path in series_paths:
        series = load_series(path)
        key = _series_key(path)
        for temat in series.tematy:
            for sub in temat.subtematy:
                rows.append(
                    Coverage(
                        series=key,
                        temat=temat.nazwa,
                        subtemat=sub.nazwa,
                        entry=by_key.get((key, temat.nazwa, sub.nazwa)),
                        lite=lite_key.get((key, temat.nazwa, sub.nazwa)),
                    )
                )
    return rows
