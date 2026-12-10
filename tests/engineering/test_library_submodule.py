"""Tier 1 (engineering) tests for the MatGraph library link (docs/library-sync.md).

The class, diagram package, fonts and registry are not in this repo: they are the git submodule
`vendor/matgraph`, shared with another project. These tests keep that link honest: the submodule is
declared and fetched, the pipeline's paths point into it, the library is versioned, and its registry
is the one the QA and the demand queue read.
"""

import json
import re
import tomllib
from pathlib import Path

import pytest

import mathpdf.render as render
from mathpdf.qa.report import matgraph_assets_dir

pytestmark = pytest.mark.engineering

ROOT = Path(__file__).resolve().parents[2]
LIBRARY = ROOT / "vendor" / "matgraph"


def test_submodule_is_declared() -> None:
    text = (ROOT / ".gitmodules").read_text(encoding="utf-8")
    assert '[submodule "vendor/matgraph"]' in text
    assert "path = vendor/matgraph" in text


def test_library_is_fetched_and_complete() -> None:
    for name in ("matgraph.cls", "matgraph-diagrams.sty", "registry.json", "VERSION", "CHANGELOG.md", "CONTRIBUTING.md"):
        assert (LIBRARY / name).is_file(), f"vendor/matgraph/{name} missing: git submodule update --init"
    assert (LIBRARY / "fonts" / "OFL.txt").is_file()


def test_library_version_is_semantic_and_in_the_changelog() -> None:
    version = (LIBRARY / "VERSION").read_text(encoding="utf-8").strip()
    assert re.fullmatch(r"\d+\.\d+\.\d+", version)
    assert f"## {version}" in (LIBRARY / "CHANGELOG.md").read_text(encoding="utf-8")


def test_pipeline_paths_point_into_the_library() -> None:
    assert render.ASSETS_DIR == LIBRARY
    assert render.MATGRAPH_CLS == LIBRARY / "matgraph.cls"
    assert render.REGISTRY_PATH == LIBRARY / "registry.json"
    assert matgraph_assets_dir() == LIBRARY


def test_registry_samples_and_goldens_exist_in_the_library() -> None:
    registry = json.loads(render.REGISTRY_PATH.read_text(encoding="utf-8"))
    assert registry["components"]
    for comp in registry["components"]:
        assert (LIBRARY / comp["reference"]).is_file(), comp["id"]
        assert (LIBRARY / comp["golden"]["image"]).is_file(), comp["id"]


def test_old_in_repo_copies_are_gone() -> None:
    """One source of truth: no second copy of the class, registry or diagram samples here."""
    assert not (ROOT / "src" / "mathpdf" / "render" / "assets").exists()
    assert not (ROOT / "state" / "diagram-registry.json").exists()
    assert not (ROOT / "samples" / "diagrams").exists()


def test_package_data_does_not_expect_assets() -> None:
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert "assets" not in json.dumps(pyproject.get("tool", {}).get("setuptools", {}))
