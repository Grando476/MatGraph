# Clean-state checklist

> Every session must leave the repository in a clean, recoverable state. Run through this
> before you stop. (Lecture 12: every session leaves a clean state.)

- [ ] **Tier 1 green:** `make check` passes (ruff, mypy, engineering tests, feature verify).
- [ ] **Tier 2 green:** `make qa` passes (content-QA gate + content tests).
- [ ] **Feature list honest:** `state/feature_list.json` reflects reality — nothing marked
      `passing` without a passing verification command; `evidence` filled in.
- [ ] **Progress updated:** `state/PROGRESS.md` has a new dated entry (what changed, what's
      next, what's blocked) and its *Current status* is still true. Keep only the latest 4 log
      entries: move the oldest verbatim to the top of `docs/history/progress-log.md`.
- [ ] **Handoff written** (if stopping mid-task): replace the block in `state/session-handoff.md`;
      move the previous one verbatim to the top of `docs/history/session-handoffs.md`.
- [ ] **No stray artifacts:** only intended files changed; `build/` is gitignored, not staged.
- [ ] **Committed:** work is committed as a clean checkpoint (`git status` clean).
- [ ] **No half-applied edits:** no broken imports, no partially-written files.
