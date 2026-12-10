"""Golden-render guard (content-QA — diagram layer).

Rasterizes a compiled PDF and compares it byte-for-byte against a stored golden PNG. This is the
regression guard behind the "unchanged render" discipline (docs/diagram-library.md): a registered
component's reference sample must keep rendering pixel-identical to its recorded golden.

Reproducibility depends on the PDF being compiled with a pinned ``SOURCE_DATE_EPOCH`` and on the
same rasterizer settings used to mint the golden (``pdftoppm -r <dpi>``). Golden images are
environment-sensitive (font versions etc.); they are the guard for *this* toolchain, not a
cross-machine invariant.
"""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

GOLDEN_DPI = 150


@dataclass
class GoldenResult:
    ok: bool
    skipped: bool
    problems: list[str]


def _rasterize_first_page(pdf_path: Path, out_dir: Path, dpi: int) -> Path | None:
    prefix = out_dir / "page"
    subprocess.run(
        ["pdftoppm", "-r", str(dpi), "-png", "-f", "1", "-l", "1", str(pdf_path), str(prefix)],
        capture_output=True,
        text=True,
        timeout=120,
        check=True,
    )
    pages = sorted(out_dir.glob("page*.png"))
    return pages[0] if pages else None


def compare_to_golden(pdf_path: Path, golden_png: Path, *, dpi: int = GOLDEN_DPI) -> GoldenResult:
    """Byte-compare the first page of ``pdf_path`` (rasterized at ``dpi``) to ``golden_png``.

    Returns ``skipped=True`` (non-failing) when ``pdftoppm`` is unavailable — the environment
    can't verify the render rather than the render being wrong.
    """
    if shutil.which("pdftoppm") is None:
        return GoldenResult(ok=True, skipped=True, problems=["pdftoppm unavailable — not verified"])
    if not pdf_path.is_file():
        return GoldenResult(ok=False, skipped=False, problems=[f"pdf not found: {pdf_path}"])
    if not golden_png.is_file():
        return GoldenResult(ok=False, skipped=False, problems=[f"golden not found: {golden_png}"])

    with tempfile.TemporaryDirectory(prefix="mathpdf-golden-") as tmp:
        rendered = _rasterize_first_page(pdf_path, Path(tmp), dpi)
        if rendered is None:
            return GoldenResult(ok=False, skipped=False, problems=["rasterization produced no page"])
        if rendered.read_bytes() == golden_png.read_bytes():
            return GoldenResult(ok=True, skipped=False, problems=[])
        return GoldenResult(
            ok=False,
            skipped=False,
            problems=[f"render differs from golden {golden_png} (regenerate if intended)"],
        )
