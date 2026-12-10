# Requirements — Math Educational PDF Pipeline

> STATUS: **v1 draft (2026-07-11)** from requirements gathering. Sections marked _(assumption)_
> or listed under Open Questions still need confirmation before the affected features start.

## 1. Purpose & audience

Generate Polish-language educational materials for **matura** (Polish secondary-school exit
exam) mathematics. The pipeline is designed for two tracks — **podstawowa** (basic) and
**rozszerzona** (extended) — but **for now input is podstawowa only**; rozszerzona is deferred.
Track "selects content" (which subtematy/exercises apply), so single-track v1 needs no
depth-switching logic.

Each output is a self-contained document that **teaches one _subtemat_ (subtopic)**: an
explanation of the concept plus worked, step-by-step example solutions. The materials are for
students preparing for the matura; tone and depth are pedagogical (lecture-notes style), in
correct Polish mathematical language and typography.

## 2. Domain model & input

Input is a JSON file describing a curriculum slice. The hierarchy is **temat → subtemat**
(the curriculum database has no dział level in what the pipeline consumes; output paths are
`build/<temat>/<subtemat>`). Two formats are accepted and normalised to the same model
(`src/mathpdf/input/`): the **series** format below (`tematy[]`; an optional top-level `dzial`
label is ignored) and the **database topic export** — one temat per file, read natively
(`name`, `subtopics[]` ordered by `sort_order`, `task_groups[]` → zadania categories; the
multiple-choice `question`/`options` become the exercise content and the option at
`correct_index` its answer; `importance` → `waznosc`; see `input/export.py`).

```
[dzial — optional label, ignored]
└── tematy[]  (topics, e.g. "Potęgi o wykładniku całkowitym")
    └── subtematy[]  (subtopics = ONE output document, e.g. "Notacja wykładnicza")
        ├── nazwa           subtopic name
        ├── waznosc         importance 1–5
        ├── waznosc_opis    importance label (e.g. "Bardzo ważne!")
        ├── kolor           priority colour (Czerwony=high, Żółty=standard, Szary=low)
        └── zadania         map: skill-category-name -> [ {id, content, correct_answer} ]
```

**Critical semantics of `zadania`:** the exercises are **NOT** the problems to be solved in the
output. They are **scope hints** — they name the *categories* of skill in the subtemat and give
*sample* exercises (with sample answers) illustrating each category's type and difficulty. The
pipeline uses them, together with knowledge of matura-style problems, to understand what to
teach. Categories may be empty (only the title is given).

Reference samples: `input/potegi_o_wykladniku_calkowitym.json` (series format; the legacy `sample_series.json` and `funkcja_liniowa_series.json` were removed on 2026-10-08), `input/liczby_naturalne_i_calkowite.json` (database export).

**Data-quality note:** the current sample is **invalid JSON** (a `zadania` key
`"Przedstawianie liczb w postaci jednej potęgi"` is missing its value near line 243). Input
**schema + syntax validation must be an explicit pipeline stage** (Tier 1 engineering gate);
malformed input must fail fast with a clear error, never silently.

## 3. Output

- **One document per subtemat**, emitted as **both `.tex` and `.pdf`** side by side (the LaTeX
  source is a deliverable, not just an intermediate).
- Language: **Polish** (LaTeX with proper Polish typography — babel/polski, correct math
  notation and diacritics).
- Contents per document:
  1. **Theory / explanation** — lecture-notes teaching of the concept (definitions, rules,
     intuition), scoped to the subtemat. **Length target is a capability bar, not a page count:**
     a student who reads it should be able to solve *similar matura exercises on their own*.
  2. **Worked solutions** — step-by-step solutions to **AI-invented example exercises**. The
     number of examples per skill category is **driven by the variety of exercise types that
     appear in the matura exam** for that category (more distinct types ⇒ more worked examples),
     not a fixed count.
- **House style = the MatGraph document class** (`vendor/matgraph/matgraph.cls`).
  Every generated PDF uses it, so output is coherent by construction. Key facts:
  - **Engine: LuaLaTeX** (fontspec + TeX Gyre Pagella body / Inter headings + unicode-math);
    **not pdflatex**. Teal brand palette, boxed environments.
  - Content is expressed through MatGraph's API — `\mgchapter{}`, `\section`/`\subsection`,
    and the environments `definition`, `theorem`, `proof`, `tip`, `problem`+`solution`, and
    `plot` (each with an optional `[title]`/`[level]`/`[caption]`). The generator emits these,
    never raw colours/fonts.
  - **Diagrams are in scope**: MatGraph ships named TikZ/pgfplots styles for **number-line**
    diagrams (`mg/numline`, `mg/interval1..R`, closed/open endpoints), 2D **geometry**
    (`mg/geoline`, `mgrightangle`, …), and function **plots** (`mg/axis`, `mg/plot1..3`). The
    generator produces these diagrams where a topic calls for them (e.g. intervals, geometry).
  - **The class is not final: the diagram/component layer will grow.** Its identity layer is
    stable; shapes/graphs are seeded on demand into a `matgraph-diagrams.sty`, with a constrained
    freeform escape hatch and a harvest loop. Governed by `docs/diagram-library.md`.
  - Reference document: `good_examples/zbiory_dzialania-na-przedzialach.tex`.
  - The class is authored by the user and "mostly right" — small fixes expected as we build.
- `kolor` / `waznosc` fields in the input are **not used** by the pipeline — ignore them.

## 3a. Lite edition (added 2026-10-15)

From 2026-10-15 every subtemat gets a **second, very simplified PDF: the "lite" edition**, next to the
full one. Details and design: `docs/lite-version.md`.

- **One lite document per subtemat**, `build/<temat>/<subtemat>/lite/<subtemat>.{tex,pdf}` (+ answers sidecar); the full edition is `build/<temat>/<subtemat>/detail/<subtemat>.*`.
- **Purpose:** the absolute minimum needed to understand the subtemat: no rigorous definitions, no
  special cases or proofs. Plain words, the idea, one worked example, one or two short exercises.
- **Authored from scratch, independently** of the full edition (own plan, own write; it does not
  read or shorten the full document), but within the same subtemat scope and the same house style.
- Same gates as any document (compile, structure, house style, SymPy answers) and the same
  maker/checker separation (an independent evaluator, never the author); the human accepts it.
- The full edition stays the primary product; the lite edition never replaces it.

## 4. Functional requirements

1. Parse and **validate** an input series (schema + JSON syntax); reject malformed input.
2. Iterate subtematy; for each, run the generate → render → content-QA pipeline.
3. **Invent example exercises** per skill category appropriate to the subtemat and matura style
   — do not copy the input's sample exercises verbatim.
   - Generation for a subtemat receives the **enclosing `temat` as context** (its sibling
     subtematy), so the document stays within its own scope and doesn't stray into material that
     belongs to a neighbouring subtemat.
4. Generate Polish **theory** and **step-by-step worked solutions** for the invented exercises.
5. Typeset to LaTeX and render one **PDF per subtemat**.
6. Run **content QA** (Tier 2) on every generated document; block/flag failures.
7. Track per-subtemat status so a run is resumable and reports what passed/failed.

## 5. Content generation (Claude Code, human-supervised)

**Decision (2026-07-11): the generate stage is a human-supervised Claude Code session, not an
external LLM API.** There is no `anthropic` SDK, no API keys, and no per-token cost model. A
"role-play" skill turns a Claude Code session into a matura content author; the human drives it,
reviews, and keeps editorial control. See **`docs/authoring-workflow.md`** for the full design.

- **Author** (maker) — the `/author-subtemat` skill
  (`.claude/skills/author-subtemat/SKILL.md`): produces the `.tex` + a machine-checkable answers
  sidecar for one subtemat, human-in-the-loop.
- **Evaluator** (independent checker) — the `/evaluate` skill
  (`.claude/skills/evaluate/SKILL.md`): a **separate** session that sees only the finished
  artifact + `state/evaluator-rubric.md`, never the authoring transcript; writes its verdict to
  `<stem>.evaluation.md`. Maker/checker separation (§6) is preserved: the author never grades its
  own pedagogy.

Rationale: matura content is correctness- and pedagogy-sensitive and the human wants direct
control over the produced text; supervised Claude Code authoring trades autonomous scale for
human editorial control plus the repo's existing verification backstop (compile + structural +
house-style + golden diagrams + SymPy answer-verification). Cost is the human's Claude Code usage.

*(Superseded: the earlier autonomous-Claude-API design — generator/checker model tiers
`haiku-4-5`/`sonnet-4-6`, Batches API, prompt caching — is dropped.)*

## 6. Correctness & quality — the crux (Tier 2 content QA)

Because exercises are **AI-invented**, there is no supplied ground-truth answer to gate against.
Correctness must be *earned* by layered verification:

1. **Symbolic / numeric verification (final result)** — wherever an invented exercise is
   computable, verify the worked solution's **final answer** programmatically (e.g. SymPy).
   Intermediate-step verification is **out of scope for v1** (final result + AI review is enough
   for now). Exercises whose final result can't be checked are flagged, never silently shipped.
2. **Independent AI checker** — a separate Claude Code session or fresh subagent (the `/evaluate` skill; see
   §5 and `docs/authoring-workflow.md`) reviews correctness, pedagogy, difficulty, and Polish
   language against `state/evaluator-rubric.md`, seeing only the artifact — not the authoring
   transcript. The author never grades its own output.
3. **Compilation + structural checks** — the machine-checkable LaTeX layers already in
   `src/mathpdf/qa/` (compiles cleanly; balanced delimiters/environments; no placeholders).

The input's sample `correct_answer` values are **reference material** (style/difficulty
calibration), not gates.

## 7. Non-functional requirements

- **Reproducibility** — a given input + config + seed should produce comparable output;
  generation runs and their QA verdicts are logged as evidence.
- **Resumability / batch** — processing a whole series must be resumable per subtemat.
- **Determinism of checks** — QA gates are deterministic and re-runnable.
- **Cost/latency awareness** — generation is human-supervised Claude Code (no paid LLM API, no
  per-token cost); cost is the human's Claude Code usage. See `docs/authoring-workflow.md`.

## 8. Constraints & assumptions

- Stack: Python 3.12 + LaTeX (`pdflatex`); Polish LaTeX support required.
- Output is PDF only (no HTML/web output in scope now).
- No pipeline feature code starts until this doc + `docs/definition-of-done.md` are approved.

## 9. Out of scope (for now)

- Worksheets/exams as separate products, answer-only keys, non-Polish languages.
- Interactive/web delivery, a hosted API, or a UI.
- Auto-generating a curriculum: the input series is provided, not discovered.

## 10. Decisions & remaining questions

**Resolved (2026-07-11):**
- Track: **podstawowa only** for now (§1); rozszerzona deferred.
- Exercises per category: **driven by matura exercise-type variety**, not a fixed count (§3).
- `kolor` / `waznosc`: **not used** — ignored (§3).
- Template: **no branding, but one coherent shared house style across all documents** (§3).
- Generation: **human-supervised Claude Code** via the `/author-subtemat` skill — **not** an
  external LLM API (superseded the earlier haiku/sonnet model-tier plan) (§5,
  `docs/authoring-workflow.md`).
- Verification depth: **final result + AI review**; no intermediate-step symbolic check in v1 (§6).
- Sample input JSON error: **fixed** (the former `sample_series.json` is gone; its only unique temat now lives in `input/potegi_o_wykladniku_calkowitym.json`).

**Resolved (2026-07-11, round 2):**
- Output paths: `build/<temat>/<subtemat>/detail/<subtemat>.{tex,pdf}` (since 2026-10-15; `lite/` beside it) — both `.tex` and `.pdf` (§3);
  path segments are ASCII slugs of the input names (rule: `docs/authoring-workflow.md`
  § "Output naming").
- Theory length: capability bar — student can independently solve similar exercises (§3).
- Generation context: the subtemat's **enclosing `temat`** (sibling subtematy) is passed so the
  generator respects scope boundaries (§4).

**Resolved (2026-10-15):**
- Lite edition: one per subtemat, written from scratch independently of the full edition, with idea +
  1 worked example + 1-2 exercises per section (§3a, `docs/lite-version.md`).

**Still open:**
1. ~~**LaTeX template**~~ — **resolved 2026-07-11:** the user's `matgraph.cls` (LuaLaTeX) is the
   house style (see §3, `docs/architecture.md`). Known-imperfect bits are fixed as they are hit
   (e.g. `\subsection` renders as light grey text, not visually distinct from body text).
2. **Batch input** — process one series file per run vs a directory of them (minor; assume one
   file per run, extendable).
