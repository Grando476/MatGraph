"""Shared recipe for rendering a reference sample the same way every time (stdlib only).

This is the golden-render recipe: lualatex with SOURCE_DATE_EPOCH pinned, then page 1 rasterized at
150 dpi with pdftoppm. The harness QA (mathpdf.qa.golden) uses the same recipe; keep them in step.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE_DATE_EPOCH = "1600000000"
GOLDEN_DPI = 150


def have_tools() -> list[str]:
    """Names of required tools that are missing (empty when the environment is complete)."""
    return [t for t in ("lualatex", "pdftoppm") if shutil.which(t) is None]


def compile_sample(tex: Path, workdir: Path) -> Path:
    """Compile ``tex`` with the library root on TEXINPUTS; return the PDF path or raise."""
    env = dict(os.environ, TEXINPUTS=f"{ROOT}//:{os.environ.get('TEXINPUTS', '')}", SOURCE_DATE_EPOCH=SOURCE_DATE_EPOCH)
    r = subprocess.run(
        ["lualatex", "-interaction=nonstopmode", "-halt-on-error", f"-output-directory={workdir}", str(tex)],
        capture_output=True, text=True, env=env, cwd=workdir, timeout=300,
    )
    pdf = workdir / (tex.stem + ".pdf")
    if r.returncode != 0 or not pdf.is_file():
        tail = "\n".join(r.stdout.splitlines()[-15:])
        raise RuntimeError(f"{tex.name}: lualatex failed\n{tail}")
    return pdf


def render_first_page(tex: Path) -> bytes:
    """The bytes of page 1 of ``tex`` as a 150-dpi PNG (what the golden image must equal)."""
    with tempfile.TemporaryDirectory(prefix="matgraph-") as tmp:
        work = Path(tmp)
        pdf = compile_sample(tex, work)
        subprocess.run(
            ["pdftoppm", "-r", str(GOLDEN_DPI), "-png", "-f", "1", "-l", "1", str(pdf), str(work / "page")],
            capture_output=True, text=True, timeout=120, check=True,
        )
        pages = sorted(work.glob("page*.png"))
        if not pages:
            raise RuntimeError(f"{tex.name}: rasterization produced no page")
        return pages[0].read_bytes()
