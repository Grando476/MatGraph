# Session handoff

> Only the **latest** handoff lives here. Before ending a session mid-task, replace this block with a
> new one (what you did, verification state, what is open for the human, known defects, next step) and
> move the previous block verbatim to the top of `docs/history/session-handoffs.md`.

## Handoff — 2026-10-24 (lite 31 / 35; pipeline guide, diagram kit and state split done; repo green)

- **What I did:** accepted lite „Metody zliczania” (rev 6); wrote `docs/PIPELINE.md` and cut the README to an entry point; built the shareable **MatGraph kit** (`make kit`,
  `kit/`, `scripts/build_kit.py`, `tests/content/test_kit.py`); split the diary from the state (`state/PROGRESS.md` = current status + latest 4 entries, history in `docs/history/`).
- **State of verification:** `make check` and `make qa` green; register valid: detail 26 accepted / 9 not started, **lite 31 accepted / 4 not started**.
- **Open, needs the human:** (a) the rest of the cleanup list from the repo assessment: one canonical examples area (`good_examples/`, `golden_blocks/`, `golden_documents/`,
  `archive/`), whether to commit accepted documents (they exist only in gitignored `build/`), merge `AGENTS.md` into `CLAUDE.md`, delete `matgraph.cls:Zone.Identifier`,
  rename the "hats" as workflows in all docs; (b) next lite subtemat: Układ współrzędnych (4), likely needs diagram components; (c) `req-006` (tree of possibilities) open;
  (d) send the kit to the friend (`make kit`, then `dist/matgraph-kit.zip`) and ask whether the TeX package list in its README works on their machine.
- **Library split (later the same day):** the class, diagrams and registry are now the repo `~/projects/matgraph` (v1.0.0), a submodule here (`vendor/matgraph`). It has **no remote yet**: decide a host, publish, `git submodule set-url`, give the friend access (`docs/library-sync.md` §5). Registry teal/charcoal wording is now fixed in the library, not here.
- **Known defects, not scheduled:** registry summaries say teal/charcoal while the theme renders pink (copied into the kit's `DIAGRAMS.md`); `page_breaks` misses a stranded
  heading at a page bottom; lite documents sit at the 4-page edge.
- **Next step:** read `STARTUP_CHECKLIST.md`, `state/PROGRESS.md`, `make progress`; then pick from (a) to (c).

