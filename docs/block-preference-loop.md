# Block-preference loop ("RLHF") → golden blocks

**Goal:** raise the quality of every generated PDF. Passing the rubric is not the same as
being good. The first subtemat passed `/evaluate` and the human was still unsatisfied. Text
rules (`state/author-preferences.md`) say what to avoid; **golden blocks** show what good looks
like. This loop builds them from the human's choices.

Mode: 🏆 **Compare** — skill `/compare-blocks <temat>/<subtemat> [block]`
(`.claude/skills/compare-blocks/SKILL.md`). Driver: `scripts/compare_blocks.py`. Machinery:
`src/mathpdf/blocks/`.

## The loop

```
block list (human confirms) → brief → 5 independent variants (parallel subagents, random seeds)
   → machine gates per variant → one comparison PDF, A–E shuffled
   → human: winner + why (+ borrow)   ── or "none" + note → next round of the same block
   → recorded → optionally promoted to golden (explicit yes) / why promoted to a standing rule
```

- **Block** = one self-contained teaching unit, ≈ one `\section` of a subtemat (e.g. „Jak
  rozkładać liczbę na czynniki pierwsze”, „Ile liczba ma dzielników”). Each subtemat's block
  list is proposed by the agent, confirmed by the human, and stored in the log.
- **Variation.** Claude Code has no temperature setting. "Higher temperature" means 5 subagents
  with **separate contexts**, the same brief, and a random `seed.md` each: fresh example numbers,
  a soft opening nudge, "make bold choices". No variant is assigned a teaching strategy.
- **Gates before the human sees anything.** Each variant must pass fragment shape, lualatex
  compile, house style, and SymPy answers (tags ↔ sidecar 1:1). A failing variant is fixed
  mechanically or regenerated; if it still fails, it is shown and flagged as failed.
- **Bias control.** Letters are assigned in shuffled order; the letter → `vN`/seed map stays in
  `round.json` and is not shown to the human.
- **The human is the only judge** (maker never grades its own content, CLAUDE.md #5). The agent
  produces and records. It never ranks, recommends, or picks a variant.
- **Memory.** Compiles run sequentially. Subagents must not compile: one MatGraph lualatex compile
  peaks at ~800 MB, and parallel compiles crashed WSL (2026-10-04).

## Data contract (validated by `make check`)

| File | Committed | Contents |
|---|---|---|
| `build/compare/<stem>/<block>/round-N/` | no | `vN/{seed.md,block.tex,block.answers.json,standalone.tex}`, `brief.md`, `round.json`, `comparison.{tex,pdf}` |
| `state/block-preferences.json` | yes | `blocks: {stem: [{id, title}]}`, `rounds: [{id, date, stem, block, round, variants[{letter, variant, seed, gates_ok}], winner (A–E or null), why, borrow, winner_path, promoted_golden}]` |
| `golden_blocks/winners/<stem>/<block>-rN.tex` (+ `.answers.json`) | yes | every round's winning fragment |
| `golden_blocks/<stem>/<block>.tex` + `golden_blocks/registry.json` | yes | golden blocks: `{id, stem, block, title, path, tags ⊆ [theory, method, worked-example, visual], source_round, date}`; target **8** |

Rules (in `src/mathpdf/blocks/record.py`): `why` is always required; a winner must be one of
the letters shown and its fragment must be committed; `winner: null` ("none") has no winner path
and cannot be golden. Each golden block traces to a round with `promoted_golden: true`, and the
reverse holds too. There is **one golden per block**: promoting a later round replaces the earlier
one. Writes happen only through the CLI, which validates the would-be state before saving.

## How golden blocks are used

- `/author-subtemat` §1 reads every golden block as the style reference (match tone, density,
  structure and use of visuals; don't copy content). `good_examples/…` stays as a fallback until
  there are 3 golden blocks.
- `/evaluate` treats the golden style as the human's intended style.
- A general "why" can become a standing rule in `state/author-preferences.md` (human says yes).

## Progress

`.venv/bin/python scripts/compare_blocks.py status` shows golden count / 8, each subtemat's
blocks, and the rounds per block with the last verdict.
