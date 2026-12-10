"""Registry-driven diagram QA (content-QA — diagram layer).

Reads ``vendor/matgraph/registry.json`` (the generator<->QA contract) and validates every
registered component through its reference sample: compile (lualatex) + structural + house-style
checks (via :func:`run_content_qa`), then the golden-render guard. This is what keeps the diagram
library honest as it grows — a component is only "seeded"/"harvested" once this passes.
"""

from __future__ import annotations

import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from mathpdf.qa.golden import GOLDEN_DPI, compare_to_golden
from mathpdf.qa.report import CheckResult, QAReport, run_content_qa


MAX_QA_WORKERS = 4
# Measured peak RSS of one MatGraph lualatex compile is ~800 MB (fontspec + unicode-math), so
# budget 1 GiB per worker. Four unbounded workers OOM-crashed a 6.7 GiB WSL VM.
_BYTES_PER_WORKER = 1 << 30


def _mem_available_bytes() -> int | None:
    """``MemAvailable`` from ``/proc/meminfo``, or ``None`` where it cannot be read."""
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) * 1024
    except (OSError, ValueError, IndexError):
        pass
    return None


def qa_workers() -> int:
    """How many lualatex compiles may run at once.

    ``MATHPDF_QA_WORKERS`` overrides; otherwise use at most half of the available memory, so the
    QA gate never starves the machine (or the WSL VM) it runs on.
    """
    override = os.environ.get("MATHPDF_QA_WORKERS")
    if override:
        return max(1, int(override))
    available = _mem_available_bytes()
    if available is None:
        return 1
    return max(1, min(MAX_QA_WORKERS, available // 2 // _BYTES_PER_WORKER))


def load_registry(registry_path: str | Path) -> dict[str, Any]:
    """Load and parse the diagram registry JSON."""
    data: dict[str, Any] = json.loads(Path(registry_path).read_text())
    return data


def run_component_qa(
    component: dict[str, Any], *, repo_root: Path, dpi: int = GOLDEN_DPI
) -> QAReport:
    """Compile + lint a component's reference sample, then compare it to its golden render."""
    reference = repo_root / str(component["reference"])
    report = run_content_qa(reference, compile_pdf=True)

    golden = component.get("golden")
    if golden and report.pdf_path is not None:
        result = compare_to_golden(report.pdf_path, repo_root / str(golden["image"]), dpi=dpi)
        problems = [f"SKIPPED: {p}" for p in result.problems] if result.skipped else result.problems
        report.checks.append(CheckResult("golden_render", result.ok, problems))
    elif golden:
        # No PDF produced (compile already failed) — record the guard as unmet, not silently skipped.
        report.checks.append(CheckResult("golden_render", False, ["no PDF produced to compare"]))

    return report


def run_registry_qa(
    registry_path: str | Path, *, repo_root: Path, dpi: int = GOLDEN_DPI
) -> list[QAReport]:
    """Run per-component QA for every component in the registry.

    Components are independent (each compile has its own temp dir and a PDF named after its
    sample), so they run concurrently — the work is subprocess-bound (lualatex, pdftoppm) — with
    the pool bounded by :func:`qa_workers`. Reports keep registry order.
    """
    registry = load_registry(registry_path)
    components: list[dict[str, Any]] = registry.get("components", [])
    if not components:
        return []
    with ThreadPoolExecutor(max_workers=min(qa_workers(), len(components))) as pool:
        return list(pool.map(lambda c: run_component_qa(c, repo_root=repo_root, dpi=dpi), components))
