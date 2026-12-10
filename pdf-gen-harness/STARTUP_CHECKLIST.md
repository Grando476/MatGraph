# Startup checklist

> Output of the initialization phase. Read this first every session — it tells you the current
> state, how to start, and where things live.

## Current state

The live status (phase, content counts, next steps, known defects) is the **Current status** section of
`state/PROGRESS.md`; it is the single place that is kept up to date. This file only holds what does not change:

- Pipeline: `docs/PIPELINE.md` (generate with `/author-loop`, evaluate, accept, improve with `/compare-blocks`, share with `make kit`).
  Generation is human-supervised Claude Code (no LLM API, `docs/authoring-workflow.md`).
- Stack: Python 3.12 + LaTeX (+ `sympy`). Output engine **LuaLaTeX** (the harness smoke uses pdflatex). PDF theme neobrutalist
  (tag `pre-neobrutalism` = the old look).
- Verification: Tier 1 `make check`, Tier 2 `make qa`; features in `state/feature_list.json`.
- Diagram demand queue: `.venv/bin/python scripts/diagram_requests.py` (open requests are Develop work items).
- Distant TODO list (do not start unless asked): `state/backlog.md`. Older log and handoffs: `docs/history/`.

## Start commands

```bash
./init.sh      # first time on a machine: venv, deps, LaTeX check, smoke PDF, tests
make check     # Tier 1 — engineering tests
make qa        # Tier 2 — content QA
make all       # both tiers
make progress  # content progress: which subtematy are authored / evaluated / to do
make help      # list all targets
```

Session start: `make check` always; `make qa` only when the session touches Tier-2 areas
(content, diagrams, `matgraph.cls`/`.sty`, QA code) or the system/TeX Live changed. Session end:
both, always (`state/clean-state-checklist.md`).

## Read order for context

1. `STARTUP_CHECKLIST.md` (this file)
2. `state/PROGRESS.md` — current status, latest entries, what's next (older: `docs/history/`)
3. `state/feature_list.json` — source of truth for "done"
4. `CLAUDE.md` — hard constraints & command reference
5. `docs/testing-strategy.md` — the two-tier testing model

## Structure

```
CLAUDE.md / AGENTS.md    agent instructions (entry point)
docs/                    topic docs (requirements, DoD, architecture, standards, testing, loop)
state/                   system-of-record: PROGRESS, feature_list (harness), subtemat-register
                         (content progress), registries, handoff, checklists, rubric
src/mathpdf/             pipeline package: generate/ (empty stub — generation is Claude Code, not code), qa/ (content QA — implemented)
tests/engineering/       Tier 1 tests            tests/content/  Tier 2 tests
scripts/                 verify.py (Tier 1 runner), qa_report.py (Tier 2 runner), verify_answers.py,
                         subtemat_register.py, compare_blocks.py, author_loop.py, diagram_requests.py
samples/                 canonical LaTeX artifacts    build/  rendered output (gitignored)
init.sh / Makefile       bootstrap + verification gates
```

## Before you stop

Run through `state/clean-state-checklist.md`.
