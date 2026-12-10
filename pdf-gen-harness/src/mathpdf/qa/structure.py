"""Structural / semantic checks over LaTeX source (content-QA layer 2).

Pure string analysis — no compilation. Each function returns a list of human-readable problem
strings (empty means the check passed).
"""

from __future__ import annotations

import re

# Placeholder tokens that must never survive into generated output.
_PLACEHOLDER_TOKENS = ("TODO", "FIXME", "XXX", r"\PLACEHOLDER", "LOREM IPSUM")


def _strip_comments(source: str) -> str:
    """Remove LaTeX line comments (unescaped %) so they don't skew delimiter counts."""
    out: list[str] = []
    for line in source.splitlines():
        idx = 0
        while idx < len(line):
            ch = line[idx]
            if ch == "\\":  # skip escaped char (e.g. \% \\)
                idx += 2
                continue
            if ch == "%":
                break
            idx += 1
        out.append(line[:idx])
    return "\n".join(out)


def check_placeholders(source: str) -> list[str]:
    """No leftover authoring placeholders in the source."""
    text = _strip_comments(source)
    upper = text.upper()
    return [f"leftover placeholder token: {tok!r}" for tok in _PLACEHOLDER_TOKENS if tok.upper() in upper]


def check_inline_math_delimiters(source: str) -> list[str]:
    """Inline math `$...$` delimiters are balanced (even count of unescaped, non-`$$` dollars)."""
    text = _strip_comments(source)
    # Ignore display-math $$...$$ by removing paired $$ first.
    text = text.replace("$$", "")
    count = len(re.findall(r"(?<!\\)\$", text))
    if count % 2 != 0:
        return [f"unbalanced inline math '$' delimiters (found {count}, expected an even number)"]
    return []


def check_environments_balanced(source: str) -> list[str]:
    """Every \\begin{env} has a matching \\end{env}."""
    text = _strip_comments(source)
    begins = re.findall(r"\\begin\{([^}]+)\}", text)
    ends = re.findall(r"\\end\{([^}]+)\}", text)
    problems: list[str] = []
    from collections import Counter

    bc, ec = Counter(begins), Counter(ends)
    for env in bc.keys() | ec.keys():
        if bc[env] != ec[env]:
            problems.append(f"environment {env!r} unbalanced: {bc[env]} \\begin vs {ec[env]} \\end")
    return problems


def check_document_skeleton(source: str) -> list[str]:
    """Minimum viable LaTeX document skeleton is present."""
    text = _strip_comments(source)
    problems: list[str] = []
    if not re.search(r"\\documentclass", text):
        problems.append("missing \\documentclass")
    if r"\begin{document}" not in text:
        problems.append("missing \\begin{document}")
    if r"\end{document}" not in text:
        problems.append("missing \\end{document}")
    return problems


def run_structural_checks(source: str) -> dict[str, list[str]]:
    """Run all structural checks. Returns {check_name: [problems]}."""
    return {
        "document_skeleton": check_document_skeleton(source),
        "environments_balanced": check_environments_balanced(source),
        "inline_math_delimiters": check_inline_math_delimiters(source),
        "placeholders": check_placeholders(source),
    }
