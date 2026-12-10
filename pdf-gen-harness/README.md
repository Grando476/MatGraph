# mathpdf — how to use this repo

A Python + LaTeX system that produces Polish **matura** mathematics teaching PDFs (one per
*subtemat*), plus the **harness** that keeps the work reliable across many sessions. Content is
authored by **Claude Code** under your supervision; there is no external LLM API.

**The whole process on one page: [`docs/PIPELINE.md`](docs/PIPELINE.md).**

## The workflows

| I want to… | Run | Result |
|---|---|---|
| ✍️🔁 **Generate** a subtemat | `/author-loop <temat>/<subtemat>` (`--lite` for the short edition) | plan → your approval → write → independent check → up to 3 fix rounds |
| 🔎 **Evaluate / accept** | `/evaluate <stem> review` (starts by itself after a PASS) | your decision and opinions recorded; `accepted` only on your explicit yes |
| 🏆 **Improve quality** | `/compare-blocks <temat>/<subtemat>` | 5 variants of a block → you pick → golden blocks |
| 📦 **Sync** the shared diagram library | `git submodule update --remote vendor/matgraph` | pinned MatGraph version, see `docs/library-sync.md` |
| 🛠️ **Develop** the machinery | just describe the engineering task | code/docs/skills, green `make check` + `make qa` |

Rules that keep them apart:

- **One workflow per session.** Don't author content and change the pipeline in the same session.
  Default is Develop; to author, invoke `/author-loop` (or `/author-subtemat` for interactive co-writing).
- **The maker never grades its own work.** Every role in `/author-loop` is a fresh subagent;
  `/evaluate` refuses to grade a document authored in its own session.
- **Gaps stop the author, they don't get improvised.** A diagram no registered component can draw is
  filed in `state/diagram-requests.json`; build it in a Develop session, then rerun.

## First-time setup

```bash
./init.sh        # fetches the MatGraph submodule, venv, deps, LaTeX check, smoke PDF, tests
make all         # Tier 1 + Tier 2, should be green
```

Needs `python3`, `make`, `git`, `lualatex` (pipeline engine), `pdflatex` (smoke). Fonts: Plus Jakarta
Sans (bundled in the library, `vendor/matgraph/fonts/`), TeX Gyre Pagella Math / Cursor.

## Commands

```bash
make check       # Tier 1: ruff + mypy + engineering tests + feature verify
make qa          # Tier 2: content QA (compile + structure + house style + golden diagrams)
make all         # both
make progress    # every subtemat: not started / authored / pass / accepted
make golden      # golden-block status
make kit         # read-only MatGraph kit (zip) for someone who only uses the diagrams
make library-check   # the shared library's own gate
```

Two tiers, never conflated (`docs/testing-strategy.md`): Tier 1 tests the Python machinery,
Tier 2 tests the generated LaTeX/PDF and is a pipeline stage in its own right.

## What lands where

| File (same stem) | What it is | Written by |
|---|---|---|
| `<subtemat>.tex` | the document (source of truth) | author |
| `<subtemat>.pdf` | rendered output | author, via the QA gate |
| `<subtemat>.answers.json` | machine-checkable answers (SymPy re-derives) | author |
| `<subtemat>.evaluation.md` | independent verdict and findings | evaluator |

All under `build/<temat>/<subtemat>/<edition>/` (`detail` or `lite`). `build/` is gitignored; the
committed record of what is done is `state/subtemat-register.json`.

## Map of the repo

- `docs/PIPELINE.md` — **start here**: generate, evaluate, accept, improve, maintain.
- `CLAUDE.md` / `AGENTS.md` — instructions for the Claude Code agent. `STARTUP_CHECKLIST.md` — current state.
- `.claude/skills/` — roles: `author-loop` (orchestrator), `author-subtemat` (maker), `evaluate` (checker), `compare-blocks`.
- `docs/` — topic docs: `authoring-workflow`, `loop-engineering`, `block-preference-loop`, `lite-version`,
  `requirements`, `definition-of-done`, `architecture`, `diagram-library`, `testing-strategy`, `pdf-standards`.
- `state/` — system of record: `feature_list.json` (harness progress), `subtemat-register.json` (content
  progress), `author-preferences.md` (your standing rules), `evaluator-rubric.md`, diagram registry and
  request queue, `PROGRESS.md` (current status + latest log entries; older in `docs/history/`), checklists.
- `src/mathpdf/` — pipeline package: `input/`, `qa/`, `blocks/`, `render/` (paths to the library).
- `scripts/` — runners (`qa_report.py`, `verify_answers.py`, `author_loop.py`, `compare_blocks.py`, …).
- `vendor/matgraph/` — **the MatGraph library** (class, diagrams, registry, kit generator): a git submodule shared with another project, `docs/library-sync.md`.
- `golden_blocks/`, `golden_documents/` — your picked style references. `samples/` — canonical LaTeX for the QA gate.
- `input/` — curriculum exports. `build/` — output (gitignored).
