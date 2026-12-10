# mathpdf — AI harness for a math educational PDF pipeline

A Python + LaTeX pipeline (to be built) that generates educational mathematics PDFs. This
repository is first and foremost a **harness**: a closed-loop working system that keeps an AI
coding agent reliable across long, multi-session work. Right now the pipeline itself does not
exist yet — only the harness and a smoke-level example.

## Start here (every session): first, which hat?

There are **five modes** (see `README.md`). Determine which one applies before doing anything:

- **✍️ Author mode** — the human invokes `/author-subtemat`, or asks to author/create/write the
  *content* for a subtemat. Load the `author-subtemat` skill and follow it; you are a content
  author, **not** an engineer. Do **not** start engineering work or modify the pipeline machinery.
  If the human's intent is ambiguous between authoring and engineering, **ask** — don't assume.
- **🔁 One-console workflow (standard)** — the human invokes `/author-loop <stem or subtemat name>`:
  you only orchestrate fresh author and evaluate subagents (first authoring with the human's plan
  approval relayed, max 3 fix rounds, then the human's acceptance via `/evaluate <stem> review`,
  `docs/loop-engineering.md`); never write or grade content yourself, never accept for the human.
  This is how a subtemat is normally produced; `/author-subtemat` directly is the interactive fallback.
- **🔎 Evaluate mode** — the human invokes `/evaluate` (or asks for an independent review of an
  authored subtemat). Load the `evaluate` skill; you are the independent checker — grade only,
  never edit the artifact or machinery. Refuse if this session authored the document (an orchestrating `/author-loop` session did not).
- **🏆 Compare mode** — the human invokes `/compare-blocks` (5 variants of a block → they pick →
  golden blocks). Load the `compare-blocks` skill; produce and record only — the human is the
  sole judge. Current main goal; see `docs/block-preference-loop.md`.
- **🛠️ Develop mode** — anything else (building/fixing the harness, pipeline, QA, diagrams, docs).
  This is the default. Proceed with the steps below.

**Develop-mode startup:**

1. Read `STARTUP_CHECKLIST.md` — current state, start commands, project structure.
2. Read `state/PROGRESS.md` — current status + latest entries (older history: `docs/history/`).
3. Read `state/feature_list.json` — the source of truth for what is "done".
4. If the environment is not set up yet: run `./init.sh`.
5. Verify at start: `make check` (Tier 1) always; `make qa` (Tier 2) only if the session will
   touch content, diagrams, `matgraph.cls`/`.sty` or QA code, or the system/TeX Live changed.
   Before you finish: **both**, always.

## Hard constraints (do not violate)

1. **Requirements and the Definition of Done are set** (v1) — see `docs/requirements.md` and
   `docs/definition-of-done.md`. Build against them; revise the doc first if a decision changes.
2. **Two testing environments, never conflated** — see `docs/testing-strategy.md`:
   - Tier 1 (engineering): Python code, via `make check`.
   - Tier 2 (content QA): the generated LaTeX/PDF artifacts, via `make qa`. This is a core
     pipeline stage, not dev tooling.
3. **Never mark a `feature_list.json` item `passing` without its verification command actually
   passing.** State transitions are earned by evidence, not by "the code looks done".
4. **A content-generating feature is not `passing` until its content-QA (Tier 2) gate passes.**
5. **The maker never grades its own content.** Tier 2 quality checks use an independent
   verifier against `state/evaluator-rubric.md`.
6. **Leave a clean state every session** — see `state/clean-state-checklist.md`: repo green
   (`make check` + `make qa`), `state/PROGRESS.md` updated, everything committed.
7. **Keep this file small.** Details live in `docs/`; do not inline them here.

## Commands

| Command | What it does |
|---|---|
| `./init.sh` | One-time bootstrap: venv, deps, LaTeX check, smoke PDF, tests. |
| `make check` | Tier 1: `ruff` + `mypy` + `pytest tests/engineering` + `scripts/verify.py`. |
| `make qa` | Tier 2: content-QA gate over `samples/` + `tests/content`. |
| `make all` | `check` then `qa`. |
| `make render` | Render the sample LaTeX to `build/`. |
| `make progress` | Per-subtemat content status: authored / evaluated pass\|fail / not started. |
| `make golden` | Block-preference loop status: golden blocks / 8, rounds per block. |

## Topic docs (read on demand)

- `docs/PIPELINE.md` — the whole process on one page (generate, evaluate, accept, improve, maintain).
- `docs/requirements.md` — requirements for the pipeline (v1 complete).
- `docs/definition-of-done.md` — what "done" means (harness rule + product DoD, v1).
- `docs/architecture.md` — pipeline stages & settled decisions.
- `docs/pdf-standards.md` — math typesetting / PDF quality standards.
- `docs/diagram-library.md` — the MatGraph diagram library (a pinned submodule) from this repo's side: demand queue, QA.
- `docs/library-sync.md` — **keeping this repo and the other project in sync with the shared MatGraph library**.
- `docs/authoring-workflow.md` — generation = human-supervised Claude Code (`/author-subtemat`), not an LLM API.
- `docs/testing-strategy.md` — the two-tier testing & QA strategy (**read this**).
- `docs/block-preference-loop.md` — 🏆 Compare mode: block variants → human pick → golden blocks.
- `docs/loop-engineering.md` — the automated author→evaluate fix loop (`/author-loop`, wired) and the future autonomous loop.

## Layout

`src/mathpdf/` pipeline package (`generate/`, `qa/`) · `tests/engineering` + `tests/content`
· `scripts/` verification runners · `state/` system-of-record (feature list = harness progress,
`subtemat-register.json` = content progress, `block-preferences.json` = compare rounds) ·
`vendor/matgraph/` the MatGraph library (git submodule: class, diagrams, registry; `docs/library-sync.md`) · `golden_blocks/` human-picked golden blocks · `docs/` topic docs ·
`samples/` canonical LaTeX artifacts · `build/` rendered output (gitignored).
