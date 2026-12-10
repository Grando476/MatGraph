"""render — assemble LaTeX and produce the PDF for a subtemat (Tier 2 render stage).

The house style is the **MatGraph** document class, `matgraph.cls` from the MatGraph library
(git submodule `vendor/matgraph`, see docs/library-sync.md) — a LuaLaTeX class
(fontspec + Plus Jakarta Sans + unicode-math, neobrutalist theme) that all generated documents use, so
output is coherent by construction (see docs/requirements.md §3). Generated `.tex` only supplies
content via MatGraph's environments (`definition`/`theorem`/`tip`/`problem`/`solution`/`plot`,
`\\mgchapter`) and named TikZ/pgfplots styles — never raw colours or fonts.

IMPORTANT: MatGraph requires **LuaLaTeX** (not pdflatex). The rendering code and the Tier 2
content-QA compile step must invoke `lualatex` with this assets dir on TEXINPUTS.
"""

from pathlib import Path

# The MatGraph library (class, diagram package, fonts, registry): a pinned git submodule.
LIBRARY_DIR = Path(__file__).resolve().parents[3] / "vendor" / "matgraph"

# Directory to put on TEXINPUTS: the library root holds matgraph.cls, matgraph-diagrams.sty, fonts/.
ASSETS_DIR = LIBRARY_DIR

# The diagram registry (the generator<->QA contract) lives in the library.
REGISTRY_PATH = LIBRARY_DIR / "registry.json"

# The house-style document class (LuaLaTeX).
MATGRAPH_CLS = LIBRARY_DIR / "matgraph.cls"
