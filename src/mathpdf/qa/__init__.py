"""qa — content QA for generated LaTeX/PDF artifacts (Tier 2).

This is a CORE pipeline stage, not developer tooling: it validates the material the pipeline
produces. See docs/testing-strategy.md. Layers:

    1. compilation correctness  -> qa.compile  (pdflatex, or lualatex for MatGraph docs)
    2. structural / semantic     -> qa.structure
    2b. house-style compliance   -> qa.style    (MatGraph diagram colour discipline)
    2c. page breaks               -> qa.pagebreaks (split boxes logged by matgraph.cls)
    3. golden-render guard        -> qa.golden   (registered diagrams stay pixel-stable)
    3b. answer verification       -> qa.verify_answers (SymPy re-derives the answers sidecar)
    4. pedagogical quality        -> rubric-driven, independent checker (state/evaluator-rubric.md)

`run_content_qa` orchestrates the per-document machine-checkable layers (1, 2, 2b). `run_registry_qa`
drives them plus the golden guard over every registered diagram component (vendor/matgraph/registry.json).
The quality layer (4) is intentionally kept as a human/independent-agent step so the generator never
grades its own work (maker/checker separation).
"""

from mathpdf.qa.registry import load_registry, run_component_qa, run_registry_qa
from mathpdf.qa.report import CheckResult, QAReport, matgraph_assets_dir, run_content_qa
from mathpdf.qa.verify_answers import (
    AnswersReport,
    AnswersSidecar,
    AnswersValidationError,
    VerifyResult,
    load_answers,
    validate_answers,
    verify_answers_file,
    verify_sidecar,
)

__all__ = [
    "AnswersReport",
    "AnswersSidecar",
    "AnswersValidationError",
    "CheckResult",
    "QAReport",
    "VerifyResult",
    "load_answers",
    "load_registry",
    "matgraph_assets_dir",
    "run_component_qa",
    "run_content_qa",
    "run_registry_qa",
    "validate_answers",
    "verify_answers_file",
    "verify_sidecar",
]
