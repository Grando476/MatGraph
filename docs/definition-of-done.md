# Definition of Done

> STATUS: **v1 draft (2026-07-11)**, derived from `docs/requirements.md`. Refine as open
> questions close. Two layers: the **harness rule** (how any feature is marked done) and the
> **product DoD** (when a generated subtemat document is publishable).

## A. Harness rule — any feature

Enforced through `state/feature_list.json` (see `docs/testing-strategy.md`). A feature is done
only when:

1. **Behavior statement** — precise, observable behavior.
2. **Executable verification command** — returns success/failure.
3. **Evidence** — the command ran and passed (commit hash + output recorded in `evidence`).
4. **State** — set to `passing` only after (2) passes; never by inspection.
5. **Clean state** — repo green (`make check`, and `make qa` for content features) + committed.

## B. Product DoD — a generated subtemat document

A per-subtemat PDF is **done / publishable** only when all hold:

### Structure & language
1. Contains a **theory/explanation** section teaching the subtemat, in correct **Polish**,
   sufficient that **a student who reads it can solve similar matura exercises on their own**
   (capability bar, not a page count).
2. Contains **worked step-by-step solutions** to **AI-invented example exercises**, covering the
   subtemat's skill categories (count ∝ matura exercise-type variety per category).
3. Exercises are **invented**, not copied verbatim from the input's sample `zadania`; the
   number of worked examples reflects the matura exercise-type variety for each category.
4. Content matches the **podstawowa** track (the only track in v1) in scope and depth.
5. The document uses the **MatGraph class** (`matgraph.cls`) via its environments only
   (`\mgchapter`, `definition`/`theorem`/`tip`/`problem`/`solution`/`plot`) — no raw
   colours/fonts — so it is consistent with every other generated document. Diagrams
   (number-line/geometry) use MatGraph's named TikZ styles.

### Correctness (Tier 2 — the crux)
6. **Every computable invented exercise has its final result symbolically/numerically verified**
   (e.g. SymPy). Intermediate steps are not machine-verified in v1. Any exercise whose final
   result cannot be verified is made verifiable or flagged — never silently shipped.
7. **Independent AI checker** (a separate Claude Code session or a fresh subagent — the `/evaluate` skill, which
   sees only the artifact, not the authoring transcript; see `docs/authoring-workflow.md`) passes
   the document against `state/evaluator-rubric.md`: mathematical correctness, clarity, difficulty
   fit, Polish language — all at least *pass*; verdict recorded in `<stem>.evaluation.md`. The
   answers sidecar's `answer_check`s are re-derived by the SymPy verifier (final-result check,
   §6.1).

### Artifact quality (Tier 2 — machine-checkable)
8. LaTeX **compiles** with **LuaLaTeX** (MatGraph requires it) with zero errors and within the
   warning thresholds; both the `.tex` source and the rendered `.pdf` are written to
   `build/<temat>/<subtemat>/<edition>/<subtemat>.*`.
9. **Structural checks** pass: balanced math delimiters and environments, valid document
   skeleton, no leftover placeholder tokens (`src/mathpdf/qa/`).

### Provenance
10. **Evidence recorded**: generation inputs (subtemat id, model, seed), the verification
    verdicts (symbolic results + checker report), and the output PDF path are logged so the
    result is reproducible and auditable.

## C. Definition of Done for the *pipeline run* (a whole series)

11. Every subtemat in the input either produced a **publishable** PDF (B) or is recorded as
    **blocked** with a reason; the run leaves a clean state and a summary report. No subtemat is
    silently skipped.
