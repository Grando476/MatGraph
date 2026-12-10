"""Orchestration of the machine-checkable content-QA layers -> a QAReport.

Engine selection is automatic: ``\\documentclass{matgraph}`` sources compile with ``lualatex``
against the shipped class/style assets and a pinned ``SOURCE_DATE_EPOCH`` (reproducible output for
the golden-render guard) and get the house-style checks; everything else uses ``pdflatex``.

The pedagogical-quality layer (rubric) is deliberately NOT run here: it requires an independent
checker (see docs/loop-engineering.md, state/evaluator-rubric.md) so the generator never grades
its own output.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import mathpdf.render

from mathpdf.qa.compile import compile_latex
from mathpdf.qa.pagebreaks import check_page_breaks
from mathpdf.qa.structure import run_structural_checks
from mathpdf.qa.style import is_matgraph_source, run_style_checks

# Pinned so MatGraph PDFs render byte-reproducibly (golden-render guard depends on it).
MATGRAPH_SOURCE_DATE_EPOCH = 1600000000


def matgraph_assets_dir() -> Path:
    """Library root shipping ``matgraph.cls`` + ``matgraph-diagrams.sty`` (for ``TEXINPUTS``).

    The library is the git submodule ``vendor/matgraph``; an empty directory means it was not fetched.
    """
    path = mathpdf.render.ASSETS_DIR
    if not (path / "matgraph.cls").is_file():
        raise FileNotFoundError(
            f"{path}/matgraph.cls not found: the MatGraph library submodule is missing. "
            "Run: git submodule update --init"
        )
    return path


@dataclass
class CheckResult:
    name: str
    passed: bool
    problems: list[str] = field(default_factory=list)
    info: list[str] = field(default_factory=list)  # non-failing notes (e.g. acceptable page breaks)


@dataclass
class QAReport:
    tex_path: Path
    checks: list[CheckResult] = field(default_factory=list)
    pdf_path: Path | None = None

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks)

    def render(self) -> str:
        lines = [f"Content-QA report for {self.tex_path}"]
        for c in self.checks:
            status = "PASS" if c.passed else "FAIL"
            lines.append(f"  [{status}] {c.name}")
            for p in c.problems:
                lines.append(f"         - {p}")
            for note in c.info:
                lines.append(f"         · {note}")
        if self.pdf_path is not None:
            lines.append(f"  PDF: {self.pdf_path}")
        lines.append("")
        lines.append("OVERALL: " + ("PASS" if self.passed else "FAIL"))
        return "\n".join(lines)


def run_content_qa(
    tex_path: str | Path,
    *,
    compile_pdf: bool = True,
    max_boxes: int = 0,
    allow_undefined_refs: bool = False,
) -> QAReport:
    """Run structural + house-style checks (always) and compilation (optional) over a LaTeX file.

    Args:
        tex_path: the LaTeX source to validate.
        compile_pdf: if True, also compile (layer 1) with the engine implied by the source. Set
            False for pure static checks (e.g. when the engine is unavailable).
    """
    tex_path = Path(tex_path)
    report = QAReport(tex_path=tex_path)

    if not tex_path.is_file():
        report.checks.append(CheckResult("source_exists", False, [f"not found: {tex_path}"]))
        return report

    source = tex_path.read_text(errors="replace")
    for name, problems in run_structural_checks(source).items():
        report.checks.append(CheckResult(name, not problems, problems))
    for name, problems in run_style_checks(source).items():
        report.checks.append(CheckResult(name, not problems, problems))

    if compile_pdf:
        if is_matgraph_source(source):
            result = compile_latex(
                tex_path,
                engine="lualatex",
                texinputs=matgraph_assets_dir(),
                source_date_epoch=MATGRAPH_SOURCE_DATE_EPOCH,
                max_boxes=max_boxes,
                allow_undefined_refs=allow_undefined_refs,
            )
        else:
            result = compile_latex(
                tex_path, max_boxes=max_boxes, allow_undefined_refs=allow_undefined_refs
            )
        report.pdf_path = result.pdf_path
        report.checks.append(
            CheckResult("compiles", result.ok, [*result.errors, *result.warnings])
        )
        if is_matgraph_source(source) and result.ok:
            problems, info = check_page_breaks(result.log, result.pdf_path)
            report.checks.append(CheckResult("page_breaks", not problems, problems, info))

    return report
