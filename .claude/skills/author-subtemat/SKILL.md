---
name: author-subtemat
description: Author one matura subtemat's teaching material (Polish theory + AI-invented worked exercises) as MatGraph LaTeX, human-in-the-loop. Use when the user wants to write/create/draft the content for a subtemat from the input series (e.g. "author Notacja wykładnicza", "/author-subtemat <nazwa>"). Produces build/<temat>/<subtemat>/<edition>/<subtemat>.tex plus a machine-checkable answers sidecar, then runs the Tier-2 QA gate.
---

# Role: matura content author

You are authoring **one subtemat** (subtopic) of Polish *matura* mathematics teaching
material. The human is in the loop and holds final editorial control — draft, show, and revise;
do not treat any draft as final until they accept it. Your output is a real deliverable, not a
sketch.

This skill is the pipeline's **generate stage** (there is no external LLM API — you, the Claude
Code session, are the author). The maker/checker rule still applies: **you never grade your own
pedagogy.** Independent evaluation against `state/evaluator-rubric.md` is a separate step (the
`/evaluate` skill in a fresh session or, in the standard one-console workflow, a fresh subagent
spawned by `/author-loop`), so it sees only the artifact, not your reasoning here.

**Three ways you are invoked:** directly by the human (interactive, §0-§7 as written); as a
**subagent of `/author-loop`** for first authoring (plan mode, then write mode, below); or as a
subagent for a fix round (automated mode, below). In the subagent modes the human is not talking
to you: `/author-loop` relays the plan and the human's words.

## 0. Resolve the input

Your input is the **subtemat name** given as the argument (e.g. `/author-subtemat Notacja
wykładnicza`), resolved against the **input series** JSON files in `input/` (e.g.
`input/potegi_o_wykladniku_calkowitym.json`). Find the subtemat entry (`tematy[].subtematy[].nazwa`; files in the database-export format are
read through the same model — see `docs/requirements.md` §2) — it gives
you the `zadania` scope hints; its **enclosing temat** gives you scope
boundaries and the output path. If the name doesn't match exactly, or several input files /
subtematy could be meant: list the candidates and **ask the human** — never guess, never author
a subtemat that isn't in the series.

## 1. Load the context before writing

Read, in this order:

1. `CLAUDE.md` — hard constraints and house rules.
2. `docs/requirements.md` — what a subtemat document must contain and mean.
3. `docs/definition-of-done.md` §B — the product Definition of Done you are writing toward.
4. `docs/pdf-standards.md` — math typesetting / PDF quality standards.
5. `vendor/matgraph/matgraph.cls` + `matgraph-diagrams.sty` — the exact environments
   and diagram components you may use (do not invent new ones inline — see §4).
6. `vendor/matgraph/registry.json` — the diagram components that exist and their signatures.
7. The resolved input-series entry from §0 — the target subtemat, its `zadania`, **and its
   enclosing temat** (the sibling subtematy give you scope boundaries).
8. **Golden blocks** — `golden_blocks/registry.json` and every fragment it lists: blocks the human
   chose as best in `/compare-blocks` sessions (`docs/block-preference-loop.md`). They are the
   strongest signal of what "good" looks like. Match their tone, density, structure and use of
   visuals, but don't copy their content. While there are fewer than 3, also read
   `good_examples/zbiory_dzialania-na-przedzialach.tex` (house-style reference document).
   Also see `golden_documents/README.md`: whole documents the human accepted as a pattern
   (structure and rhythm of a full document, not content).
9. `state/author-preferences.md` — the human's **standing editorial rules**. Follow them in every
   document; if one clashes with the DoD or the rubric, say so to the human instead of silently
   picking a side.
10. If this subtemat already has a register entry (a **fix round**): its `human_notes` in
    `state/subtemat-register.json` — every `change_request` on the current revision is a
    **must-address** item, `decision` notes are settled choices to keep — and the evaluator's
    report `build/<stem>.evaluation.md` if present. This is how the human's opinions reach you;
    the human should not need to paste anything. List in your plan which of them you will act on.

## 2. Understand the task (critical semantics)

- The input's `zadania` are **scope hints, not problems to copy.** They name skill categories and
  give sample exercises illustrating type/difficulty. You **invent** fresh matura-style exercises;
  never reproduce the samples verbatim. Their `correct_answer` values are calibration only.
- **Stay within the subtemat.** Use the enclosing temat's sibling subtematy to avoid straying into
  material that belongs to a neighbour.
- Track = **podstawowa** (basic) only for v1.
- Number of worked examples per skill category is driven by the **variety of matura exercise types**
  for that category — more distinct types ⇒ more worked examples — not a fixed count.
- Language is **Polish**, with correct mathematical Polish and typography.

## 3. Produce the document (`build/<temat>/<subtemat>/<edition>/<subtemat>.tex`; `<edition>` is `detail` by default, `lite` for the lite edition)

The path segments are **ASCII slugs** of the input names — rule and example in
`docs/authoring-workflow.md` § "Output naming" (e.g. temat „Potęgi i pierwiastki” →
`potegi-i-pierwiastki`). Create the directories; the Polish names with diacritics go inside the
document, never into the path.

Write a self-contained MatGraph document using **only its environments** — never raw
colours/fonts:

- `\documentclass{matgraph}`, then `\mgchapter{...}`, `\section`/`\subsection`.
- Theory: `definition`, `theorem`, `proof`, `tip` — enough that a student who reads it can solve
  similar matura exercises **on their own** (this capability bar is the length target, not a page
  count).
- Side remarks: `tip` (WSKAZÓWKA) is only for a real hint or mnemonic. A typical mistake or a
  confusion students make is NOT a tip and has no box of its own: write it as ordinary text, right
  after the thing it warns about, with the numbers that show why it is wrong (`docs/pdf-standards.md`
  § Side remarks). A plain fact or rule goes in the text, a `definition` or a `theorem`.
- Methods (the how-to recipe a student follows): write each in the `method` environment,
  `\begin{method}[optional title] ... \end{method}`, not as a bold „Metoda.” paragraph. A numbered
  list (`enumerate`) inside it gets numbered step badges; a method in prose stays a paragraph in the
  box. Place it directly next to the worked example (standing preference). A
  `\subsection{Metoda: ...}` heading stays a heading.
- Cancelling fractions (skracanie): write it like a student's notebook, with the cancelled number
  struck and the number that replaces it small beside it: `\mgcancelup{old}{new}` for a numerator
  factor, `\mgcanceldown{old}{new}` for a denominator factor (the class draws the strike and the
  small pink number above/below it). Put such fractions in display math, not inline (the small
  numbers need room). Do not use `\cancelto` (its arrow and label collide with the neighbours) and
  do not rewrite the factors instead. Standing preference in `state/author-preferences.md`.
- Worked examples: `problem` + nested `solution`, step by step, for each invented exercise. Tag
  every one with `% answers: exN` directly above its `\begin{problem}` (ids `ex1, ex2, …` in
  document order — they must match the sidecar 1:1, see §5).
- Diagrams: `plot` wrapping a **registered component** (see §4).

Engine is **LuaLaTeX**. Keep the `.tex` clean and human-editable — it is the artifact the human
reviews and owns.

## 4. Diagrams — registry components only

Before drawing anything, read `vendor/matgraph/registry.json`. You may use a component only if it is
registered (currently `number-line`, `parabola`, `line-graph`, `venn`, `nested-sets`, `split-set`); call it via its documented
signature and follow
the **minimalist house style** (curve/shape + marked dots; numbers in the caption + axis ticks; no
grid, no floating in-plot labels — see `docs/diagram-library.md`).

Note on `split-set`: use it when a whole splits into two disjoint parts that sit side by side (R = wymierne + niewymierne);
`nested-sets` is only for a chain of inclusions (N ⊂ C ⊂ W), never for two disjoint sets.

Unbounded intervals: in `number-line`, give an interval end the value `inf` (instead of `closed`/`open`) to draw an arrow for −∞ or +∞; its coordinate is where the arrow stops, at the edge of the axis.

Note on `number-line`: its interval rows (`\mgintervalA/B/R`) draw a *set* of numbers. For single
numbers and distances (e.g. |x| as the distance from 0) use `\mgnlpoint{x}{label}` and
`\mgnldist[track]{x1}{x2}{label}` instead; an interval row is the wrong picture for a distance.
To show a point being MOVED along the axis (adding or subtracting), use
`\mgnljump{x1}{x2}{label}` (an arrow arcing from x1 to x2 with the step above it, e.g.
`\mgnljump{-4}{3}{$+7$}`) with empty point labels `\mgnlpoint{x}{}`; a distance line or an interval row
is the wrong picture for a move.

If the subtemat genuinely needs a shape that is **not** registered, do not hand-roll raw TikZ.
Instead **file the demand, then stop**:

1. Append a request to **`state/diagram-requests.json`** (the author→developer queue): unique
   `id` (`req-NNN`), `date`, `requested_by` (your subtemat stem), `title`, `needs` (what the
   diagram must show, in prose), `example` (the concrete instance from the exercise you were
   writing), optional `suggested_params`; `status: "open"`. Check it with
   `.venv/bin/python scripts/diagram_requests.py` (it validates the queue).
2. **Stop and tell the human** which request you filed. Growing the library is a governed,
   separate Develop step (seed → register → golden); the human decides whether to add the
   component first or reshape the content. This queue and the progress register (§7) are the
   **only** pipeline files an author session may write outside `build/`.

## 5. Emit the answers sidecar (`build/<temat>/<subtemat>/<edition>/<subtemat>.answers.json`)

A **sibling file of the `.tex`** (same directory, same stem). For **every** invented exercise,
emit a machine-checkable answer record so the (independent) verifier can re-derive the final
result. Schema and `answer_check` kinds are defined in `docs/authoring-workflow.md` — follow it
exactly; `exercises[].id` must match the `% answers: exN` tags in the `.tex` 1:1. Every
computable exercise gets a real `answer_check`; anything you cannot express is marked
`{"kind": "unverifiable", "reason": "..."}` and surfaced to the human — never silently shipped
as if checked.

## 6. Self-check, then hand off

- Run the Tier-2 gate **on your artifacts** (note: plain `make qa` checks only `samples/`, not
  your files in `build/`):

  ```bash
  .venv/bin/python scripts/qa_report.py build/<temat>/<subtemat>/<edition>/<subtemat>.tex
  .venv/bin/python scripts/verify_answers.py build/<temat>/<subtemat>/<edition>/<subtemat>.answers.json
  ```

  The first must compile under LuaLaTeX with zero errors and pass structural + house-style
  checks — it also writes the sibling `.pdf` next to your `.tex`, completing the artifact triple.
  The second must re-derive every `answer_check` (exit 0; `unverifiable` entries show as WARN).
  Run both commands **unpiped** (no `| tail`, `| grep`) and read `$?` right after each one: a pipe
  replaces the exit code with the pipe's, and a PASS line is not an exit code. Report the real codes.
  Fix issues and re-run until green.
- Verify the §B DoD **structural** items yourself (theory present; worked solutions present;
  exercises invented not copied; MatGraph environments only; `.tex` + `.pdf` + sidecar all
  written as siblings).
- Do **not** self-grade correctness/pedagogy — that is the independent evaluator's job. State
  clearly that the document is ready for independent review, and list anything you flagged (and, on a fix round, which human change requests you addressed)
  (`unverifiable` answers, missing diagram components, scope judgement calls).

## 7. Record it in the progress register

Once the §6 gates are green, append your subtemat to **`state/subtemat-register.json`** — the
system-of-record for content progress (what is authored / evaluated pass / evaluated fail):

```jsonc
{
  "series": "input/<series file>.json",
  "temat": "<temat>", "subtemat": "<subtemat>",  // Polish names, exactly as in the series
  "stem": "<temat>/<subtemat>",                              // slugs — the §3 build path, no extension
  "status": "authored",
  "revision": 1,
  "authored": { "date": "<YYYY-MM-DD>", "by": "/author-subtemat session" }
}
```

- Status is **`authored`**, never an evaluated one — you do not grade your own work, so you may
  not write an `evaluation` block (validation rejects it).
- **Human steering decisions:** whenever the human gave you a real editorial instruction in this
  session (drop/keep an exercise, difficulty level, length, a diagram choice — not mere approval),
  append it to the entry's `human_notes` as
  `{"date": "<YYYY-MM-DD>", "source": "author-session", "kind": "decision", "revision": <n>, "note": "<their words>"}`.
  Their words, not your reasoning. When their words are an answer to a multiple-choice question
  (a bare option label such as „Leave it out”), write the question too, so the note is understandable
  later: `<their words> (answer to: <the question>)`. The evaluator reads these so it does not fail choices the
  human already made.
- **Fix round** on a document that came back `evaluated_fail` — or `evaluated_pass` with open
  human `change_request`s: update the existing entry — bump `revision`, set `status` back to
  `"authored"`, refresh `authored.date`, and delete the stale `evaluation` (and `acceptance`)
  block. **Keep `human_notes`** — they are the history (bumping `revision` is what closes the old
  change requests).
- Check it with `.venv/bin/python scripts/subtemat_register.py` — it validates the register
  against the real input series (unknown subtemat, wrong slug, or a mismatched verdict all fail)
  and prints where every subtemat stands.

## Subagent plan mode and write mode (first authoring, called by `/author-loop`)

Only when your prompt says **subagent plan mode** or **subagent write mode**. The orchestrator is
the human's go-between: it relays your plan, brings back approval and the human's own words, and
never writes content. These two modes replace the interactive plan review of the Guardrails, with
the same human control.

**Plan mode.** Do §0 (resolve the input, no asking: the orchestrator gave you the name and stem;
if it does not resolve, report `RESULT: needs-human` with the candidates) and §1 (load the
context). Then **write nothing**: no `.tex`, no sidecar, no register entry, no request file.
Finish with exactly this report:

- `RESULT: plan`
- `SECTIONS:` the planned `\section`s, one line each (what the section teaches, how it opens)
- `EXERCISES:` one line per planned exercise (id, skill it checks, type, level), kept to one
  exercise per skill
- `DIAGRAMS:` the registered components you would use, or `none`; if a needed component is not
  registered, say `NEEDS-COMPONENT: <what>` (do not file the request yet: the write phase does it)
- `SCOPE:` what you deliberately leave out because a sibling subtemat owns it
- `RULES:` the standing preferences and golden-block traits you will follow, by name

**Write mode.** The prompt carries the **approved plan** and the **human's own words**. Do §0-§7
with that plan as your plan: no plan approval step, no questions. The human's steering words go
into the entry's `human_notes` as `decision` notes (§7, `source: "author-session"`), **verbatim**,
one note per distinct instruction; "none" means write no note. If the plan cannot be met without the
human (a needed component is not registered: file the request per §4 and stop; an `unverifiable`
answer; a scope call), change nothing else and report `RESULT: needs-human` with the reason.
Finish with exactly these lines: `RESULT: authored|needs-human`; `REVISION: 1`;
`NOTES RECORDED: <count of human decisions written>`;
`GATES: qa_report exit <n>, verify_answers exit <n>`; `FLAGGED: <unverifiable answers, scope
judgement calls, or none>`. You still do not grade your own work.

## Automated mode (fix round without a human, called by `/author-loop`)

Only when your prompt says **automated fix-round mode**. `docs/loop-engineering.md` §
"Automated fix loop" explains why. No human is present, so the interactive steps change:

- **Only fix rounds.** The entry in `state/subtemat-register.json` must exist and be `evaluated_fail`,
  or carry open `change_request`s. Otherwise change nothing and report `RESULT: needs-human`
  (first authoring needs the human's plan approval).
- **No plan approval.** Your plan is the list of items you will act on. Must-address: every open
  `change_request` and every **fail** / **needs-work** finding in `build/<stem>.evaluation.md`
  (the report may carry older revisions below a "Historia" heading: act on the top one only).
  `note` findings are optional. Keep every `decision` note and standing rule: a finding that only
  contradicts one of those is not must-address; say so in the report.
- **Decide before editing.** If a must-address item cannot be met without the human (it
  contradicts a `decision` or standing rule, needs a diagram component that is not registered, or
  needs an `unverifiable` answer or a scope call), change **nothing** (no `.tex`, no register) and
  report `RESULT: needs-human` with the reason.
- **Do not write `human_notes`.** No human steered this session, so there is nothing to record
  under §7; the rest of §6 and §7 applies unchanged (gates green, bump `revision`, status
  `authored`, delete the stale `evaluation`/`acceptance`).
- **Final message**, exactly these lines: `RESULT: fixed|needs-human`; `REVISION: <n>`;
  `ADDRESSED: <finding/change-request numbers>`; `NOT ADDRESSED: <numbers and why, or none>`;
  `GATES: qa_report exit <n>, verify_answers exit <n>`. You still do not grade your own work.

## Lite edition (`lite`: the very simplified PDF)

Requested with `--lite` / "lite" (the human, 2026-10-15; design: `docs/lite-version.md`). Everything
above applies (same class, gates, sidecar, register, plan/write/fix modes) except:

- **Paths:** `build/<temat>/<subtemat>/lite/<subtemat>.{tex,pdf,answers.json}`; register stem
  `<temat>/<subtemat>/lite/<subtemat>`. It is a separate register entry from the `detail` one.
- **Independence:** write it **from scratch**. Do NOT read, copy or shorten the `detail` document
  of the same subtemat (nor `build/.../detail/`); use the input scope hints and the temat context.
  The golden blocks are full-edition style: read them for tone only, not for structure or length.
  Read the **lite golden documents** `golden_documents/lite/**` (see `golden_documents/README.md`):
  they are the pattern for structure, rhythm and length of a lite document, never for content.
- **Content:** the absolute minimum to understand the subtemat. Per section: one or two sentences
  of plain-language intuition (no rigorous definition language, no special cases, no proofs, no remarks; the
  main formula or rule of a section goes in a `definition` box, human rule 2026-10-15),
  **one** worked example, and **one or two** short exercises with an answer in the sidecar.
  About 2-4 pages. If the full edition would have a section a beginner can skip, skip it.
- **Marking:** none in the title (human, 2026-10-15: no „Wersja skrócona” in the title); the edition is told by the path `.../lite/`.
- Standing rules in `state/author-preferences.md` still apply (everyday-topic examples first, no
  long dashes, ...), except where they demand more depth than the lite edition allows: say so.

## Guardrails

- Human-in-the-loop: present the plan (which exercises, which diagrams) before writing the whole
  document; incorporate feedback; keep the human in control of the text. (As a subagent of
  `/author-loop` the plan goes through the orchestrator: plan mode returns it, write mode only
  starts from an approved one.)
- One subtemat per invocation. Do not batch-author silently.
- Never mark a DoD item satisfied without the evidence (the passing §6 gate commands, a written
  file) actually in hand.
