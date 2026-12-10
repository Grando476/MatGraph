# Architecture — Math Educational PDF Pipeline

> STATUS: **living doc**, drafted 2026-07-11 from requirements v1, brought up to date 2026-10-05
> (generate stage = Claude Code skills, QA tiers, register, golden blocks, automated fix loop).

## Overview

For each **subtemat** in an input series, the pipeline invents matura-style example exercises,
generates Polish theory + worked solutions with Claude, typesets to LaTeX, renders a PDF, and
gates it through content QA — producing **one publishable PDF per subtemat**.

## Stages

```
input series JSON
   │  validate (schema + syntax)            [Tier 1 gate — fail fast on malformed input]
   ▼
 per subtemat (podstawowa track only in v1; generator sees the enclosing temat for scope):
   │  plan: derive skill categories from zadania hints + matura knowledge
   ▼
   │  generate (HUMAN-SUPERVISED Claude Code via the /author-subtemat skill — no LLM API):
   │     - invent example exercises per category (count ∝ matura type variety)
   │     - theory / explanation (Polish) — enough for a student to solve similar exercises alone
   │     - step-by-step worked solutions; diagrams via registered components (registry-gated)
   │     - emit a machine-checkable answers sidecar (<subtemat>.answers.json)
   ▼  .tex  (MatGraph class — \mgchapter + definition/theorem/tip/problem/solution/plot)
   │  render (LuaLaTeX + assets/matgraph.cls) ──▶ PDF   (keep BOTH .tex and .pdf in build/)
   ▼
   │  content QA (src/mathpdf/qa) — Tier 2, blocks publish:
   │     1. symbolic/numeric verification of invented exercises' FINAL result (e.g. SymPy)
   │     2. independent AI checker vs state/evaluator-rubric.md (/evaluate: a separate session or
   │        a fresh subagent; fix rounds can run automatically via /author-loop)
   │     3. compile (LuaLaTeX) + structural checks
   ▼
   record evidence in state/subtemat-register.json ──▶ status per subtemat
        (authored → evaluated_pass | evaluated_fail; absent = not started)
```

## Modules

- `src/mathpdf/input/` — schema model + validation of the series JSON. **(done — F05)**
- **generation is not a Python module** — it is the human-supervised `/author-subtemat` Claude
  Code skill (`.claude/skills/`), emitting MatGraph `.tex` + an answers sidecar. See
  `docs/authoring-workflow.md`. (`src/mathpdf/generate/` stays an empty stub.)
- `src/mathpdf/render/` — ships `assets/matgraph.cls` (stable identity) + a growing
  `assets/matgraph-diagrams.sty` (component library — see `docs/diagram-library.md`); assembles
  the `.tex` and renders with **LuaLaTeX** per subtemat.
- `src/mathpdf/qa/` — content QA. **(done through F16:)** structural + house-style checks;
  compile with engine auto-selection (lualatex for MatGraph docs, pdflatex for the harness
  smoke); golden-render guard over the diagram registry; SymPy answer verification
  (`verify_answers.py`); diagram demand queue (`diagram_requests.py`); page-break check
  (`pagebreaks.py`, F15); register + human-review records (`subtemat_register.py`,
  `preferences.py`); automated fix-loop logic (`author_loop.py`, F16). The AI checker is the
  `/evaluate` skill (a session or subagent role, not a Python module).
- `src/mathpdf/blocks/` — Compare-mode machinery (block variants, recorded rounds, golden blocks;
  F13/F14), driven by the `/compare-blocks` skill and `scripts/compare_blocks.py`.
- `src/mathpdf/naming.py` — the output-naming (slug) contract, executable so build paths are
  *derived* rather than hand-typed.
- orchestration — **partly done:** per-subtemat state and the run summary now live in the
  **subtemat register** (`state/subtemat-register.json` + `src/mathpdf/qa/subtemat_register.py`,
  reported by `scripts/subtemat_register.py` / `make progress`), which is what makes a series
  resumable: it says what is authored, evaluated pass/fail, accepted, and not started. The
  **fix loop for one subtemat** is automated (`/author-loop`, F16: fresh author/evaluate subagents,
  max 3 rounds, `docs/loop-engineering.md`). Still open: iterating across subtematy (picking the
  next one and running the whole pipeline unattended).

## Key decisions

- **House style: MatGraph** (`assets/matgraph.cls`, LuaLaTeX). Settled — see requirements §3.
- **Diagram library growth: seed-core + gated escape-hatch + harvest**, class split into
  identity `.cls` + growing `matgraph-diagrams.sty`, governed by a `vendor/matgraph/registry.json`
  contract. Settled 2026-07-11 — see `docs/diagram-library.md`.
- **Generation = human-supervised Claude Code** (the `/author-subtemat` skill), not an LLM API.
  No `anthropic` SDK, keys, or model tiers. Settled 2026-07-11 — see `docs/authoring-workflow.md`.
- **Verification depth:** final result only (no intermediate-step symbolic check in v1) —
  re-derived by the SymPy verifier from the answers sidecar. Done (F07,
  `src/mathpdf/qa/verify_answers.py`).
- **Tier 2 LuaLaTeX path:** done (F06) — engine auto-selected per document; harness smoke stays
  pdflatex by design. Fonts (Pagella, Pagella Math, Cursor, Inter, Inter Display) present.
- **Machine-verifiable invented exercises:** done — the answers-sidecar contract
  (`docs/authoring-workflow.md`) + SymPy re-derivation (F07).
- **Content progress tracking:** a validated register (`state/subtemat-register.json`, F10)
  recording per subtemat `authored` → `evaluated_pass` | `evaluated_fail`; not-started is
  *derived* from `input/*.json`, never pre-populated, so the file cannot claim progress that did
  not happen. Both role skills write it (author files `authored`; evaluator files the verdict).
- **Automated fix loop (F16, 2026-10-05):** `/author-loop` runs author fix round -> independent
  evaluation with fresh subagents (stem only), max 3 rounds, ending at `evaluated_pass`;
  first authoring and acceptance stay human. Controls in `docs/loop-engineering.md`.
- **`kolor`/`waznosc`:** ignored.

To settle when building:
- Fix the known-imperfect bits of `matgraph.cls` as we hit them (user-flagged).
- Orchestration across a run (iterate subtematy) — the register and the per-subtemat fix loop are
  done; what remains is the outer loop that picks the next subtemat.

## Data & directory contracts

- Inputs: `input/*.json` series files (podstawowa). Series-format example: `input/potegi_o_wykladniku_calkowitym.json`.
- Template: `vendor/matgraph/matgraph.cls` (LuaLaTeX). Reference document:
  `good_examples/zbiory_dzialania-na-przedzialach.tex`.
- Outputs: `build/<temat>/<subtemat>/<edition>/<subtemat>.tex` **and** `.pdf` (both kept).
- Evidence/state: `state/subtemat-register.json` — one entry per subtemat that has been worked
  on (status, revision, who authored/evaluated it, the evaluation report path). Reports live next
  to the artifact as `<stem>.evaluation.md`; since `build/` is gitignored, the register keeps the
  path, not the file.
