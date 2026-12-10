# Testing & QA strategy — two tiers

> Metadata: source = project design decision (2026-07-11). Applies to all pipeline work.
> Remove/replace only if the project stops emitting LaTeX/PDF artifacts.

This project is unlike ordinary software: it **emits mathematical LaTeX/PDF artifacts**. So
quality assurance splits into two environments that must never be conflated.

## Tier 1 — Engineering tests (the pipeline machinery)

Standard software testing of the Python code that orchestrates generation.

- **Scope:** functions, modules, data flow, error handling of `src/mathpdf/` (excluding the
  content-quality judgement itself).
- **Tools:** `pytest tests/engineering`, `ruff` (lint), `mypy` (types).
- **Gate:** `make check` → also runs `scripts/verify.py`, which executes the `engineering`-tier
  features in `state/feature_list.json`.
- **Question it answers:** *does the machine run correctly?*

## Tier 2 — Content QA (the produced artifacts) — a core pipeline stage

Validation of the **generated** LaTeX and rendered PDF. This is part of the pipeline itself
(implemented in `src/mathpdf/qa/`), not developer tooling. It runs on the pipeline's own
output. Three layers:

1. **Compilation correctness.** The generated `.tex` builds with zero errors. **Engine is
   auto-selected:** `\documentclass{matgraph}` sources compile with **`lualatex`** (against the
   shipped `matgraph.cls` + `matgraph-diagrams.sty` on `TEXINPUTS`, `SOURCE_DATE_EPOCH` pinned
   for reproducible output); everything else uses `pdflatex`. Warnings (overfull/underfull
   boxes, undefined references/citations) are gated by configurable thresholds.
2. **Structural / semantic checks.** Required environments present; math delimiters balanced
   (`$…$`, `\[…\]`, `\begin{...}…\end{...}`); labels/refs resolve; no leftover placeholder
   tokens (e.g. `TODO`, `\PLACEHOLDER`); expected sections present.
2b. **House-style compliance (MatGraph).** Hand-written diagram blocks (`tikzpicture` / `axis`)
   must express colour through `mg/*` styles and `mgColor*` tokens — no raw `xcolor` names, hex
   literals, colour models, or in-body `\definecolor`. (`src/mathpdf/qa/style.py`.)
2c. **Golden-render guard (registered diagrams).** Each component in
   `vendor/matgraph/registry.json` must render pixel-identical to its recorded golden PNG
   (150 dpi). This is the automated form of the "unchanged render" discipline. Driven by
   `scripts/qa_diagrams.py` (`src/mathpdf/qa/registry.py`), it grows as the library grows.
   Components compile concurrently, bounded by available memory (~800 MB per lualatex;
   override with `MATHPDF_QA_WORKERS`).
2d. **Answer verification (answers sidecar).** Every authored `*.answers.json`
   (contract: `docs/authoring-workflow.md`) is schema-validated, then each `answer_check` is
   **re-derived independently with SymPy** (`sympy_equiv` / `numeric` / `set_equiv` /
   `equation_solutions`); `unverifiable` entries are surfaced as WARN for the human, never
   counted as verified. Driven by `scripts/verify_answers.py`
   (`src/mathpdf/qa/verify_answers.py`).
3. **Pedagogical quality.** A rubric-driven judgement (`state/evaluator-rubric.md`): math
   correctness, clarity, appropriate difficulty, formatting. Starts as a checklist; later an
   independent LLM-judge. **Maker/checker separation applies:** the agent/model that generated
   the content must not be the one that grades it.

- **Tools:** `src/mathpdf/qa/` + `pytest tests/content`.
- **Gate:** `make qa` → `scripts/qa_report.py` (per-document checks over `samples/`) +
  `scripts/qa_diagrams.py` (registry-driven diagram QA: compile + style + golden) +
  `scripts/verify_answers.py` (SymPy re-derivation of answers sidecars) + the
  `content`-tier tests; executes the `content`-tier features in `state/feature_list.json`.
- **Question it answers:** *is the produced material correct and good?*

## How the tiers appear elsewhere

- `state/feature_list.json`: every feature has a `tier` field (`engineering` | `content`).
- A content-generating feature is **not** `passing` until its Tier 2 gate passes.
- `make all` = `make check` (Tier 1) then `make qa` (Tier 2). Both must be green to leave a
  clean state.
