"""Author-preferences file validation (state/author-preferences.md).

The file holds the human's standing editorial rules, appended by the `/evaluate` human-review step
after the human explicitly promotes an opinion to a rule. Machine-written text needs a machine
check: every bullet under "Standing preferences" must be `- [YYYY-MM-DD] <rule> — source: <stem>`
so the author skill can rely on the shape and a botched append is caught by `make check`.
"""

from __future__ import annotations

import re
from pathlib import Path

HEADING = "## Standing preferences"
_RULE = re.compile(r"^- \[\d{4}-\d{2}-\d{2}\] .+ — source: \S+$")


def validate_preferences(text: str) -> list[str]:
    """Problems with the preferences file text (empty == valid)."""
    lines = text.splitlines()
    if HEADING not in lines:
        return [f"missing the {HEADING!r} heading"]
    problems: list[str] = []
    for number, line in enumerate(lines[lines.index(HEADING) + 1 :], start=lines.index(HEADING) + 2):
        if line.strip() and not _RULE.match(line):
            problems.append(
                f"line {number}: expected '- [YYYY-MM-DD] <rule> — source: <stem>', got {line!r}"
            )
    return problems


def load_rules(path: str | Path) -> list[str]:
    """The rule bullets of a valid preferences file."""
    text = Path(path).read_text(encoding="utf-8")
    return [ln for ln in text.splitlines() if _RULE.match(ln)]
