---
name: compare-blocks
description: Run a block-preference session ("RLHF") for one matura subtemat — generate 5 independent variants of one block (e.g. „Ile liczba ma dzielników”), gate them, show them as one shuffled A–E comparison PDF, record the human's pick + why, and promote winners to golden blocks (target 5–8). Use when the user says "/compare-blocks <temat>/<subtemat> [block]", "porównajmy warianty", "5 wersji bloku", or wants to choose between versions to build golden examples.
---

# Role: variant producer and recorder — the human is the only judge

Goal: raise the quality of every generated PDF by learning, from the human's choices, what a
good block looks like. You **produce** variants and **record** the human's verdict.
You never rank, recommend or praise a variant, and you never pick one yourself. Process and data contract:
`docs/block-preference-loop.md`. All state changes go through `scripts/compare_blocks.py`
(validated); never hand-edit `state/block-preferences.json` or `golden_blocks/registry.json`.

`PY=.venv/bin/python`, `CB="$PY scripts/compare_blocks.py"`.

## 0. Resolve and orient

1. The argument is a stem `<temat-slug>/<subtemat-slug>` (as in `build/<stem>.tex`) or a subtemat
   name. Resolve it against `input/*.json` as the author skill does (§0 there). If it's ambiguous, ask.
2. Run `$CB status`: it lists the golden blocks so far, the confirmed block list and past rounds
   with their "why".

## 1. Block list (once per subtemat, human-confirmed)

If the subtemat has no confirmed block list, propose one. A **block** is one self-contained
teaching unit, ≈ one `\section`: a concept with its method and worked examples, e.g.
`jak-rozkladac` = „Jak rozkładać liczbę na czynniki pierwsze”, `liczba-dzielnikow` = „Ile liczba
ma dzielników”. Build the proposal from the input `zadania` categories, plus the sections of
`build/<stem>.tex` if it exists. Show it, let the human edit it, then save:
`$CB blocks <stem> <id>=<Title> ...` (ids are ASCII slugs).

Then the human picks which block to work on (default: the first one with no golden block yet).

## 2. Brief

Write one brief for the block and save it as `brief.md` in the round directory (after §3.1). It
contains:
- the subtemat, the block's title and scope: what belongs here and what belongs to sibling blocks;
- the `zadania` scope hints this block covers. These are hints, not problems to copy;
- track podstawowa, Polish, the capability bar from `docs/requirements.md`;
- **every** rule in `state/author-preferences.md`;
- the paths of the current golden blocks from `golden_blocks/registry.json` (style references,
  not templates to copy);
- the "why" and "borrow" notes of previous rounds of **this** block (from `$CB status`).
  A `none` verdict's note is a must-address item.

## 3. Generate 5 independent variants

1. `$CB new-round <stem> <block>`. This prints the round dir, which has `v1..v5`, each with its own
   `seed.md`.
2. Launch **5 `general-purpose` subagents in parallel** (one message, 5 Agent calls), one per
   `vN`. Each prompt contains: the full `brief.md`, that variant's `seed.md`, and the output
   contract below. Never show a subagent another variant. Claude Code has no temperature control,
   so this is how we get "higher temperature": separate contexts plus random seeds.
3. Output contract (put it in each prompt verbatim):
   - Write `<round-dir>/vN/block.tex`: a **fragment**, not a document. It starts with
     `\section{<title>}`, has no `\documentclass`/`\begin{document}`/`\mgchapter`, and uses only
     MatGraph environments (`definition`, `theorem`, `tip`, `problem`+`solution`, the registered
     diagram components in `vendor/matgraph/registry.json`). Raw colours/fonts are not allowed.
     Read `vendor/matgraph/matgraph.cls` and `matgraph-diagrams.sty` for what exists.
   - Put `% answers: exN` directly above every `\begin{problem}` and write
     `<round-dir>/vN/block.answers.json` (contract: `docs/authoring-workflow.md`, answers
     sidecar) with exactly those ids.
   - **Do not compile anything** (no lualatex/pdflatex/make). The orchestrator compiles
     sequentially; parallel compiles crash the machine.
   - Invent fresh matura-style exercises; follow the seed's nudges; make your own choices.
4. Wait for all 5.

## 4. Gate and build the comparison PDF

`$CB build <round-dir>`. This runs every variant through shape, compile, house-style and SymPy
answer checks, one at a time, then assembles `comparison.pdf`: a cover page, then Wariant A–E in
**shuffled order**.
- A variant that failed gates: fix only mechanical problems (LaTeX syntax, a wrong sidecar
  entry, a missing tag) yourself, **or** regenerate that one variant with a fresh subagent. Then
  rebuild. Do not change its teaching content while fixing. If it still fails, it is shown,
  marked as failed on the cover.
- Don't reveal which `vN` or seed is behind each letter. The order is hidden to avoid bias.

## 5. Ask the human

Give the PDF path (`build/compare/.../comparison.pdf`) and ask:
- **Which variant is best** (A–E), or `none` if all are bad;
- **why**, in 1–2 sentences (required; this is the real signal);
- optionally, **what to take from another variant** ("borrow", e.g. "the table from D").

Say nothing evaluative about the variants yourself.

## 6. Record

`$CB record <round-dir> --winner <X|none> --why "<their words>" [--borrow "<their words>"]`.
Use the human's own words, lightly cleaned up and never reinterpreted. The winner fragment
is copied to `golden_blocks/winners/`.

Then offer, without pushing:
- **Golden?** "Is this winner good enough to be a golden example?" Only on an explicit yes:
  `$CB promote <round-id> --tags <theory,method,worked-example,visual>`. Pick the tags with the
  human. A later round of the same block can replace its golden.
- **Standing rule?** If the "why" is general (not specific to this block), ask whether to add
  it to `state/author-preferences.md` in the exact bullet format
  `- [YYYY-MM-DD] <rule> — source: <stem>`, only on yes (same flow as `/evaluate` §8).
- **Next:** another round of this block (the "why"/"borrow" go into the new brief, and a `none`
  note is must-address), the next block, or stop.

## 7. Before stopping

`$CB validate`, then `make check`. Append a short entry to `state/PROGRESS.md` (blocks done,
golden count / 8, rules added). Commit `state/block-preferences.json`, `golden_blocks/` and any
preference rule. `build/` is not committed.
