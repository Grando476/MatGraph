"""Compilation correctness checks (content-QA layer 1).

Compiles a LaTeX source with a TeX engine (``pdflatex`` or ``lualatex``) and inspects the log
for errors and gated warnings. MatGraph documents require ``lualatex`` (fontspec + unicode-math);
plain samples use ``pdflatex``. The engine, search path, and a pinned ``SOURCE_DATE_EPOCH`` (for
reproducible output — needed by the golden-render guard) are all configurable per call.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class CompileResult:
    ok: bool
    pdf_path: Path | None
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    log: str = ""


# Warning patterns gated by content QA. Thresholds are configurable per call.
_OVERFULL_RE = re.compile(r"^(Overfull|Underfull)\s+\\[hv]box", re.MULTILINE)
_UNDEFINED_REF_RE = re.compile(r"(undefined references|Reference `[^']+' on page|Citation `[^']+')")


def pdf_destination(tex_path: Path, build_dir: Path = Path("build")) -> Path:
    """Where the compiled PDF is persisted.

    Sources already under ``build_dir`` — authored subtemat trees,
    ``build/<temat>/<subtemat>.tex`` — keep the PDF as a **sibling** (the artifact-triple
    contract in docs/authoring-workflow.md). Anything else (``samples/``, tests) goes flat into
    ``build_dir`` as before.
    """
    resolved = tex_path.resolve()
    if build_dir.resolve() in resolved.parents:
        return resolved.with_suffix(".pdf")
    return build_dir / (tex_path.stem + ".pdf")


def compile_latex(
    tex_path: Path,
    *,
    engine: str = "pdflatex",
    texinputs: Path | None = None,
    source_date_epoch: int | None = None,
    max_boxes: int = 0,
    allow_undefined_refs: bool = False,
    timeout: int = 180,
) -> CompileResult:
    """Compile ``tex_path`` with ``engine`` in an isolated temp dir.

    Args:
        tex_path: path to the .tex file.
        engine: TeX engine binary (``pdflatex`` or ``lualatex``).
        texinputs: extra directory prepended to ``TEXINPUTS`` so a class/style shipped outside
            the source tree (e.g. ``matgraph.cls``) is found.
        source_date_epoch: if set, pins ``SOURCE_DATE_EPOCH`` for byte-reproducible output.
        max_boxes: max allowed overfull/underfull box warnings before failing.
        allow_undefined_refs: if False, undefined \\ref/\\cite fail the check.
        timeout: seconds before the compile is aborted.
    """
    tex_path = Path(tex_path)
    if shutil.which(engine) is None:
        return CompileResult(ok=False, pdf_path=None, errors=[f"{engine} not found on PATH"])
    if not tex_path.is_file():
        return CompileResult(ok=False, pdf_path=None, errors=[f"source not found: {tex_path}"])

    env = dict(os.environ)
    if texinputs is not None:
        # Trailing ':' keeps the default search path; the extra dir takes precedence.
        prefix = f"{Path(texinputs)}:"
        env["TEXINPUTS"] = prefix + env.get("TEXINPUTS", "")
    if source_date_epoch is not None:
        env["SOURCE_DATE_EPOCH"] = str(source_date_epoch)

    with tempfile.TemporaryDirectory(prefix="mathpdf-qa-") as tmp:
        out_dir = Path(tmp)
        proc = subprocess.run(
            [
                engine,
                "-interaction=nonstopmode",
                "-halt-on-error",
                f"-output-directory={out_dir}",
                str(tex_path),
            ],
            capture_output=True,
            text=True,
            timeout=timeout,
            env=env,
        )
        log_file = out_dir / (tex_path.stem + ".log")
        log = log_file.read_text(errors="replace") if log_file.is_file() else proc.stdout

        errors: list[str] = []
        warnings: list[str] = []

        pdf = out_dir / (tex_path.stem + ".pdf")
        produced_pdf = pdf.is_file()
        if proc.returncode != 0 or not produced_pdf:
            # Collect the first few TeX error lines (they start with "!").
            tex_errors = [ln for ln in log.splitlines() if ln.startswith("!")]
            errors.extend(tex_errors[:5] or [f"{engine} exited with code {proc.returncode}"])

        box_warnings = _OVERFULL_RE.findall(log)
        if len(box_warnings) > max_boxes:
            warnings.append(
                f"{len(box_warnings)} overfull/underfull box warning(s) (max allowed {max_boxes})"
            )

        if not allow_undefined_refs and _UNDEFINED_REF_RE.search(log):
            warnings.append("undefined reference(s)/citation(s) detected")

        ok = not errors and not warnings
        # Persist the PDF to a stable location for callers that want it.
        final_pdf: Path | None = None
        if produced_pdf:
            final_pdf = pdf_destination(tex_path)
            final_pdf.parent.mkdir(parents=True, exist_ok=True)
            final_pdf.write_bytes(pdf.read_bytes())

        return CompileResult(ok=ok, pdf_path=final_pdf, errors=errors, warnings=warnings, log=log)
