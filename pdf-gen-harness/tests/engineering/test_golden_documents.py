"""Golden documents (whole accepted documents) stay a complete, readable pair.

Every ``golden_documents/**/<name>.tex`` has its ``<name>.answers.json`` next to it (valid JSON),
contains no manual layout workaround, and every lite golden is one that the register holds as an
accepted lite entry.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
GOLDEN = ROOT / "golden_documents"
TEXS = sorted(GOLDEN.rglob("*.tex"))

pytestmark = pytest.mark.engineering


def test_there_are_golden_documents() -> None:
    assert TEXS


@pytest.mark.parametrize("tex", TEXS, ids=lambda p: str(p.relative_to(GOLDEN)))
def test_golden_document_has_valid_sidecar_and_no_manual_breaks(tex: Path) -> None:
    sidecar = tex.with_suffix(".answers.json")
    assert sidecar.is_file(), f"{sidecar.name} missing next to {tex.name}"
    json.loads(sidecar.read_text(encoding="utf-8"))
    body = tex.read_text(encoding="utf-8")
    for token in ("\\newpage", "\\nopagebreak", "\\mg@needspace"):
        assert token not in body, f"{tex.name}: manual layout workaround {token}"


def test_lite_goldens_are_accepted_lite_entries() -> None:
    register = json.loads((ROOT / "state" / "subtemat-register.json").read_text(encoding="utf-8"))
    accepted = {e["stem"] for e in register["entries"] if e["status"] == "accepted"}
    for tex in (GOLDEN / "lite").rglob("*.tex"):
        temat, subtemat = tex.relative_to(GOLDEN / "lite").parts[:2]
        stem = f"{temat}/{subtemat}/lite/{subtemat}"
        assert stem in accepted, f"{stem} is not an accepted lite entry in the register"
