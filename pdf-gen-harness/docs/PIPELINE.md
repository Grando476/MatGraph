# Pipeline: how to produce, check and improve a subtemat

One page to run the whole process. Details live in the linked docs and skills; this page only says
**which command, with what input, producing what, behind which gate**.

The unit of work is one **subtemat** (a topic from `input/*.json`) in one **edition**:
`detail` (full) or `lite` (very short, `docs/lite-version.md`). Content is written by Claude Code
under your supervision (no LLM API, `docs/authoring-workflow.md`). Output is not byte-for-byte
repeatable; the **process and the gates** are.

```
input/*.json ──► GENERATE ──► EVALUATE ──► ACCEPT ──► done
 (curriculum)    /author-loop   (inside the   /evaluate
                 plan→write     loop, fresh   <stem> review
                                subagent)          │
                       ▲            │ FAIL         │ you request changes
                       └────────────┴──(max 3)─────┘
                IMPROVE (optional, quality): /compare-blocks → golden blocks
```

## 0. Setup (once per machine)

```bash
./init.sh     # venv, deps, LaTeX check, smoke PDF, tests
make all      # Tier 1 (make check) + Tier 2 (make qa); must be green
```

Needs `python3`, `make`, `git`, `lualatex` (pipeline engine), `pdflatex` (smoke).

## 1. Generate a subtemat

| | |
|---|---|
| **Command** | `/author-loop <temat>/<subtemat or subtemat name>` (add `--lite` for the lite edition) |
| **Input** | the subtemat in `input/*.json` (scope hints only; exercises are invented) |
| **You do** | approve or steer the **plan**; later give the final **acceptance** (step 3) |
| **Claude does** | plan subagent (writes nothing) → you approve → write subagent → evaluation (step 2) |
| **Output** | `build/<temat>/<subtemat>/<edition>/<subtemat>.{tex,pdf,answers.json}` |
| **Gates** | `scripts/qa_report.py` (LuaLaTeX compile, structure, house style, page breaks), `scripts/verify_answers.py` (SymPy re-derives every answer) |
| **State written** | `state/subtemat-register.json` (status `authored`) |

The console only orchestrates: it never writes or grades content. Every role is a fresh subagent.
Skill: `.claude/skills/author-loop/`, role: `.claude/skills/author-subtemat/`.

If the author needs a diagram no registered component can draw, it stops and files a request in
`state/diagram-requests.json`; build the component in a Develop session (`docs/diagram-library.md`),
then rerun.

## 2. Evaluate (independent check)

| | |
|---|---|
| **Command** | automatic inside `/author-loop`; standalone: `/evaluate <stem>` in a **fresh** session |
| **Input** | the artifact triple + `state/evaluator-rubric.md` (never the author's reasoning) |
| **Claude does** | re-runs both gates, checks answer coverage, re-derives all the maths, reads every rendered page, grades 5 dimensions (correctness, clarity, difficulty, formatting, language) |
| **Output** | `<stem>.evaluation.md` + verdict in the register (`evaluated_pass` / `evaluated_fail`) |
| **Fix loop** | on FAIL a fresh author subagent fixes, a fresh evaluator re-grades; **max 3 fix rounds**, then it escalates to you |

The evaluator only grades. It never edits the artifact (the loop checks this with an artifact digest,
`scripts/author_loop.py digest`). Skill: `.claude/skills/evaluate/`. Design: `docs/loop-engineering.md`.

## 3. Accept (your decision)

| | |
|---|---|
| **Command** | starts by itself after PASS; rerun anytime: `/evaluate <stem> review` |
| **You do** | read the PDF, then choose *Accept* / *Request changes* / *Decide later*; add opinions in your own words |
| **Claude writes** | `human_notes`, `acceptance`, optional standing rules (`state/author-preferences.md`) |
| **Result** | `accepted` (only on your explicit yes after a PASS) or an open change request that sends the loop back to a fix round |

Acceptance is never inferred from a green verdict.

## 4. Improve quality (optional)

| | |
|---|---|
| **Command** | `/compare-blocks <temat>/<subtemat> [block]` |
| **Claude does** | 5 independent variants of one block, gated, shown as one shuffled A–E PDF |
| **You do** | pick the best and say why (or "none") |
| **Result** | winners you approve become **golden blocks** (`golden_blocks/`, target 8, `make golden`), imitated by later authoring |

Skill: `.claude/skills/compare-blocks/`. Design: `docs/block-preference-loop.md`.

## 5. Check status

```bash
make progress                                       # every subtemat: not started / authored / pass / accepted
.venv/bin/python scripts/subtemat_register.py --todo  # only what is unfinished
make golden                                         # golden-block status
.venv/bin/python scripts/diagram_requests.py        # open diagram requests
```

## 6. Maintain the machinery (Develop mode)

For anything that is not content: skills, QA gates, `matgraph.cls`, diagram components, docs.
Read `STARTUP_CHECKLIST.md` and `state/PROGRESS.md`, then work under `CLAUDE.md`'s hard constraints.

```bash
make check    # Tier 1: ruff + mypy + pytest tests/engineering + scripts/verify.py
make qa       # Tier 2: content QA over samples/ + tests/content
```

Run both before you finish; leave a clean state (`state/clean-state-checklist.md`).
**One hat per session**: never author content and change the machinery in the same session.

## 7. Share and sync the diagram library

The class and diagrams live in their own repository (`matgraph`), included here as the git submodule
`vendor/matgraph`, pinned to an exact commit. Two projects use and extend it, so both change it through
pull requests, and each moves its own pin on purpose. Full workflow: `docs/library-sync.md`.

```bash
git submodule update --init                 # first time (init.sh does it)
git submodule update --remote vendor/matgraph   # take a newer library version in, then make check && make qa
make library-check                          # the library's own gate (for library changes)
make kit                                    # read-only zip for someone who only uses the diagrams
```

Adding a diagram = Develop work inside `vendor/matgraph` following its `CONTRIBUTING.md` (registry entry,
sample, golden, version + changelog), then bump the pin here and close the request in
`state/diagram-requests.json`.

## Where things live

| What | Where |
|---|---|
| Curriculum input | `input/*.json` |
| Generated artifacts (gitignored) | `build/<temat>/<subtemat>/<edition>/` |
| Content progress (committed) | `state/subtemat-register.json` |
| Harness progress ("done" = evidence) | `state/feature_list.json` |
| Your standing editorial rules | `state/author-preferences.md` |
| Grading bar | `state/evaluator-rubric.md`, `docs/definition-of-done.md` |
| Template and diagrams | git submodule `vendor/matgraph/` (`matgraph.cls`, `matgraph-diagrams.sty`, `registry.json`), see `docs/library-sync.md` |
| Shareable kit | built by the library: `make kit` -> `vendor/matgraph/dist/` |
| Style references | `golden_blocks/`, `golden_documents/` |
| Roles (skills) | `.claude/skills/{author-loop,author-subtemat,evaluate,compare-blocks}/` |

`build/` is gitignored: accepted `.tex`/`.pdf`/sidecars are not committed; the register is the record
of what is done.
