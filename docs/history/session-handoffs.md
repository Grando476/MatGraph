# Session handoffs (history)

> Older handoffs moved verbatim from `state/session-handoff.md`. Newest first. Read-only record.

## Handoff — 2026-10-18 (evening: lite edition 30 / 35 accepted; Kombinatoryka added; repo to be committed)

- **What I did (this part of the session):** ran `/author-loop --lite` for Logarytmy (3), Pierwiastki (4), Podstawy statystyki (3), Wartość bezwzględna (2) and the
  first subtemat of the new temat Kombinatoryka (`input/kombinatoryka.json`); 13 documents accepted since the last commit (`dba0d74`). „Metody zliczania” (Kombinatoryka)
  is written and evaluated PASS (rev 4) but not yet accepted (the human chose "Decide later").
- **State of verification:** register valid: detail 26 accepted / 9 not started; **lite 30 accepted, 1 evaluated_pass (awaiting acceptance), 4 not started**.
  Gates: see the commit message (`make check` and `make qa` re-run at the end of this session).
- **Open, needs the human:** (a) `/evaluate kombinatoryka/metody-zliczania/lite/metody-zliczania review` (accept or request changes); (b) next lite subtemat: Układ
  współrzędnych (4); (c) diagram request `req-006` (tree of possibilities) is open, not built: building a component is Develop work and, after the rejected req-002 /
  req-003, needs variants shown to the human first; (d) detail edition for Kombinatoryka (2) and the 7 detail subtematy not started; (e) standing-rule candidates
  still unconfirmed from earlier sessions.
- **Known defects, not scheduled:** the `page_breaks` gate checks boxes only, so a section heading stranded at the bottom of a page (rule on the next page) is missed
  by `qa_report.py` (found by a human-facing evaluator in Szacowanie); lite documents sit at the 4-page edge and authors trim content to fit; minus after `|` renders with
  binary spacing unless written `|{-}x|`; `build/README.md` manifest stale; `qa_report` leaves loose PDFs in `build/` (gitignored).
- **Lessons:** (1) spell the §7 register duty and "read every page, including page 1" out to every evaluator prompt. (2) When the human's cut request is ambiguous, record
  their words verbatim and let the author state how it was read; a later evaluator may misread it, settle with `decision` notes and re-evaluate, do not loop blindly.
  (3) Show the human any cut an author made to fit the page limit before acceptance. (4) A plan phrase that sounds right can be a false rule: check it against the first
  example before approving (Procenty: "do not divide by the larger number").
- **Next step (human):** start with `STARTUP_CHECKLIST.md`, `state/PROGRESS.md`, `make progress`; then the review of „Metody zliczania” or
  `/author-loop uklad-wspolrzednych/punkty-i-plaszczyzna --lite`.

## Handoff — 2026-10-15 (evening: lite edition, 6 / 33 accepted; temat Zbiory 2 / 3; repo green)

- **What I did (this part of the session):** authored and got accepted the lite edition of „Działania na Zbiorach” (rev 1) and „Oś liczbowa”
  (rev 2) via `/author-loop --lite`; built `\mgnljump` in the `number-line` component for the human's request (an arrow for moving a point).
  Earlier today: the whole lite infrastructure, the new `build/<temat>/<subtemat>/{detail,lite}/` layout, the first lite golden document and the
  lite temat Potęgi o wykładniku całkowitym (4 / 4).
- **State of verification:** `make check` exit 0, `make qa` exit 0 (23 content tests), register valid: detail 26 accepted / 7 not started,
  **lite 6 accepted / 27 not started**. Everything committed.
- **Open, needs the human:** (a) next lite subtemat: „Działania na Przedziałach” (last of Zbiory), then another temat (Liczby Naturalne,
  Liczby Wymierne, Wartość bezwzględna, Logarytmy, Pierwiastki, Statystyka, Liczby Niewymierne, ...); (b) add any lite document beyond the
  first to `golden_documents/lite/` (explicit yes needed; candidates: Notacja wykładnicza, Wzory na potęgach, Lokaty, Działania na Zbiorach);
  (c) 7 detail subtematy not started (Potęgi nie-całkowite 3, Układ współrzędnych 4); (d) standing-rule candidates unconfirmed from earlier
  sessions („do not justify what the reader does not need”, „introduce a concept factually”).
- **Known defects, not scheduled:** `build/README.md` manifest stale; lite documents often reach 5 pages with white space after page breaks;
  `scripts/subtemat_register.py --series` rejects register entries from other series; golden for `number-line` covers page 1 of the sample
  only (the left jump sits on page 2: checked by eye once); `qa_report` leaves loose PDFs in `build/` (gitignored).
- **Lessons:** (1) spell the §7 register duty out to every evaluator prompt (done in the loop prompts used today). (2) A human approval given
  before the plan was shown is not approval: show it, ask again. (3) Put a new typesetting need into Develop before the fix round, and look at
  the render before the author uses it. (4) Pasted PDF text arrives garbled: record it verbatim, say in the fix prompt where it points.
- **Next step (human):** `/author-loop zbiory/dzialania-na-przedzialach --lite`, or pick another temat. Start with `STARTUP_CHECKLIST.md`,
  `state/PROGRESS.md`, `make progress`.

## Handoff — 2026-10-15 (lite edition introduced; temat Potęgi całkowite 4 / 4 lite accepted)

- **What I did (this session):** introduced the **lite edition** (very simplified PDF per subtemat, from scratch, idea + 1 example + 1-2
  exercises per section; `docs/lite-version.md`), the new build layout `build/<temat>/<subtemat>/{detail,lite}/<subtemat>.*`
  (26 existing documents moved, register stems rewritten), `--edition lite` in `author_loop.py`, lite sections in skills/rubric, the first
  lite golden document (`golden_documents/lite/`), and authored + got accepted 4 lite documents (whole temat Potęgi o wykładniku całkowitym).
- **State of verification:** see the commit; register valid (26 detail + 4 lite accepted, 7 detail and 29 lite not started).
- **Open, needs the human:** (a) which temat gets lite next (all other tematy have detail only); (b) add Notacja / Wzory / Lokaty lite to
  `golden_documents/lite/`? (explicit yes needed); (c) standing-rule candidates still unconfirmed from earlier sessions; (d) the 7 detail
  subtematy not started (Potęgi nie-całkowite 3, Układ współrzędnych 4).
- **Known defects, not scheduled:** `build/README.md` manifest is stale (paths and counts); lite documents often reach 5 pages (upper edge
  of the 2-4 target, mostly white space after page breaks); `scripts/subtemat_register.py --series` rejects register entries from other series.
- **Lessons:** (1) always spell the §7 register duty out to the evaluator. (2) Never treat an approval given before the plan was shown as
  approval. (3) Ask when a human remark is ambiguous (here: „rzadziej niż co rok”).
- **Next step (human):** pick the next temat for lite (`/author-loop <temat>/<subtemat> --lite`), or a detail subtemat. Start with
  `STARTUP_CHECKLIST.md`, `state/PROGRESS.md`, `make progress`.

## Handoff — 2026-10-10 (night: Podstawy statystyki complete, 26 accepted, repo green)

- **What I did (this session):** (1) Closed the previous session's missing bookkeeping (PROGRESS, handoff, commit of register + one standing
  rule). (2) `/evaluate` review of „Mediana i dominanta”: human requested a change to section 7 („Którą miarę wybrać”: first „the measure the
  task asks for”, then real-life rules) -> `/author-loop`: rev 2 FAIL (section 7 list split, page 10 nearly empty) -> rev 3 PASS -> **accepted
  rev 3**. Podstawy statystyki is 3/3 accepted; Pierwiastki 4/4 (done earlier today); Logarytmy 3/3.
- **State of verification:** `make check` exit 0 (164 passed, F00-F17 passing) and `make qa` exit 0 (8 OVERALL PASS, 23 content tests),
  both re-run at the end of this session. Register valid: **26 accepted, 7 not started** (33 subtematy). Everything committed; `build/` untracked.
- **Open, needs the human:** (a) next temat: Potęgi o wykładniku nie-całkowitym (3, starts with „Zamiana Pierwiastków na potęgi”) or Układ
  współrzędnych (4); (b) 2 golden slots left (6 / 8); (c) standing-rule candidates still unconfirmed: „do not justify what the reader does not
  need”, „introduce a concept factually”.
- **Known defects, not scheduled:** `build/README.md` manifest is stale (says 16 accepted documents, rendered 2026-10-08; there are now 26,
  and several were rendered after the class change: refresh it with the render date and `matgraph.cls` hash); evaluator notes left open on
  Mediana (median definition covers only odd n, sidecar `answer_check` for ex4/ex5/ex7 uses hand-entered counts); earlier list unchanged
  (stranded lead-in check gaps, `\mgcancelup` tight marks, manual `\newpage` in `definicja-pierwiastka`).
- **Lessons:** (1) run `state/clean-state-checklist.md` before the last answer, even for state-only sessions (the previous one skipped it).
  (2) `make qa` recreates probe PDFs loose in `build/`; moved to `build/_old/` again. (3) Orchestrating `/author-loop` then `/evaluate review`
  in one console worked as designed: digest unchanged after each checker, acceptance only on the human's explicit yes.
- **Next step (human):** pick the next temat, then `/author-loop <stem or name>`. Start with `STARTUP_CHECKLIST.md`, `state/PROGRESS.md`,
  then `make progress`.

## Handoff — 2026-10-08 (late: temat Potęgi o wykładniku całkowitym done, build/ reorganised, 16 accepted)

- **What I did (this session):** (1) Compare: finished `zbiory/dzialania-na-przedzialach/zapis-i-os` (rounds 2-3, golden) and made two golden
  blocks from the new temat (`co-oznacza-potega`, `mnozenie-dzielenie-potegi`): **5 / 8 golden**. (2) `/author-loop`: rewrote both
  „Wartość bezwzględna” subtematy from scratch (old versions in `build/_old/archive/`), wrote the whole temat „Potęgi o wykładniku całkowitym”
  (4 subtematy, all accepted) and finished „Działania na przedziałach” (rev 7). (3) Develop: `matgraph.cls` heading room 220pt; QA check
  `qa.pagebreaks.stranded_leadins` (page ending with a colon lead-in; reads the PDF); removed legacy `input/sample_series.json` and
  `input/funkcja_liniowa_series.json` (the temat Potęgi całkowite was extracted to `input/potegi_o_wykladniku_calkowitym.json`);
  `golden_documents/` (whole-document pattern, no manual `\newpage`); reorganised `build/` and re-rendered all 16 accepted documents in the
  current style; fixed three accepted documents that failed the new gates (layout-only change requests, re-accepted).
- **State of verification:** `make all` exit 0 (check + qa); register valid: **16 accepted, 17 not started** (33 subtematy). Everything committed
  (last real commit `a811f03`; this handoff is the next one). `build/` is not tracked.
- **Where things are:** `build/README.md` is the manifest of `build/` (canonical `build/<temat>/<subtemat>.*` = only the 16 accepted documents in the
  new style; `build/_old/` = stale or temporary; `build/compare/` = compare-blocks workspace). Test runs (`make qa`) recreate probe PDFs
  loose in `build/`: move them to `build/_old/` again after a run, or fix the tests to write elsewhere.
- **Open, needs the human:** (a) standing rule candidate „introduce a concept factually, from the essence” (said after block `co-oznacza-potega`)
  was never confirmed; (b) next subtemat: the register's next is „Definicja Logarytmu”; remaining temats: Logarytmy (3), Pierwiastki (4),
  Podstawy statystyki (3), Potęgi o wykładniku nie-całkowitym (3), Układ współrzędnych (4); (c) 3 golden slots left, use them across
  different temats; (d) funkcja liniowa no longer exists as input (no export in `input/`).
- **Known defects, not scheduled:** `liczby-niewymierne/definicja-pierwiastka` still has two manual `\newpage`; `\mgcancelup/\mgcanceldown`
  marks render tight; the minus in `|-5|` gets binary-minus spacing; „Lokaty” section 4 has an inconsistent rounding chain
  (`1000*1,1001 = 1100,13`, result right); the stranded-lead-in QA check misses a lead-in ending in a full stop and a lone formula line at the
  top of a page (the human found both by eye).
- **Lessons:** (1) „pogrób” was ambiguous (bold vs remove): an author guessed wrong; when a human word is ambiguous, ask in the orchestrator
  before the fix round. (2) Take `author_loop.py digest` BEFORE spawning every checker (I skipped it twice early on and could not prove the
  checker left the artifact alone). (3) „From scratch” must be said in the write prompt, or the author edits the archived text in place.
  (4) Before deleting input files check the register: `sample_series.json` was the only source of an accepted temat.
- **Next step (human):** pick: „Definicja Logarytmu” (or another temat), a compare round for a non-powers temat, or the known defects above.
  Start with `STARTUP_CHECKLIST.md`, `state/PROGRESS.md`, then `make progress`.

## Handoff — 2026-10-07 (late: Definicja Liczby niewymiernej at rev 4, review open; `split-set` built)

- **What I did (this session):** Redid „Definicja Pierwiastka” (accepted rev 6) and authored „Definicja Liczby niewymiernej” through
  `/author-loop` (rev 4, evaluated PASS). On the human's change request (irrational numbers beside rational, not around) built the
  **`split-set`** diagram component in Develop (sample, golden, registry, author skill). All committed except the last block (see state).
- **State of verification:** `make check` + `make qa` green (exit 0); F00–F17 passing; register valid: **11 accepted, 1 awaiting
  acceptance** („Definicja Liczby niewymiernej” rev 4).
- **Open, needs the human first:** at the rev 4 review the human chose *Request changes* but gave no words, so **no change request is
  recorded** and the entry stays `evaluated_pass`. Next session: ask what they want changed, then run
  `/evaluate liczby-niewymierne/definicja-liczby-niewymiernej review` (records it), then `/author-loop` for the fix round. Or they accept.
- **Lessons:** (1) A picture the human sees only after the write phase can be wrong in kind (rings vs side by side); for a set diagram
  say in the plan which relation it shows (disjoint parts or nested). (2) Removing every forced `\newpage` fixed the half-empty pages;
  forced breaks created them. (3) I wrongly called this subtemat the last of Liczby Niewymierne; check `make progress` before saying so.
- **Next step (human):** answer the change question for rev 4; then „Wyciąganie niewymierności” (2 subtematy) or another temat.

## Handoff — 2026-10-07 (Definicja Pierwiastka redone and accepted)

- **What I did:** Re-ran the plan for „Definicja Pierwiastka” (human approved all defaults), write phase rev 4, two fix rounds
  (rev 5, rev 6), evaluator PASS, human accepted rev 6. Register: **11 accepted**. The earlier open redo item is closed.
- **State of verification:** `make check` + `make qa` green; F00–F17 passing; register valid.
- **Next step (human):** pick the next subtemat: „Definicja Liczby niewymiernej” (last of Liczby Niewymierne) or another temat; or
  more `/compare-blocks` rounds. Backlog unchanged (`state/backlog.md`; stranded headings still use a manual `\newpage`).

## Handoff — 2026-10-06 (late: Wartość bezwzględna done, Liczby Niewymierne started, "Definicja Pierwiastka" redo pending)

- **What I did (this session):** Ran six more subtematy through the one-console `/author-loop` (plan -> approval -> write -> fresh
  evaluator -> fix rounds -> human review): Zbiory (3), Liczby Wymierne (2), Wartość bezwzględna (2, all), plus F17 itself. Built along the way:
  `venn`, `nested-sets`, point/distance commands of `number-line`, `\cancel` and notebook-style `\mgcancelup/\mgcanceldown`, the
  `method` box. Committed the 9 `input/*.json` exports. 14 standing rules. Added `state/backlog.md` (distant TODO).
- **State of verification:** `make check` + `make qa` green; F00–F17 passing; register valid: **10 accepted**. Everything committed
  (the last commit of the session is the handout).
- **Open, needs the human first:** **„Liczby Niewymierne / Definicja Pierwiastka” is being redone from scratch.** The human rejected
  rev 3 ("I dont like it It will be done once again", no specific complaint, "Just I will start from scratch"). Rev 3 is archived in
  `archive/liczby-niewymierne/definicja-pierwiastka/rev3/`; its files are removed from `build/`. The register entry is still
  `evaluated_pass` rev 3 with an **open change request** and the old `human_notes` (history; the old plan-level answers are not binding).
  A fresh plan was produced and shown to the human, who answered "I will do [the clarification] at the start of the next session".
  **Do not write the document yet.** The plan: treat the subtemat as one question, „jaka liczba nieujemna podniesiona do kwadratu daje a?”;
  3 sections (pierwiastek kwadratowy / jak obliczyć, method box: ask, bracket between known squares, check / pierwiastek w wyrażeniach i
  zadaniach z treścią), 5 MCQ exercises (definition fact, √169, √0,49 decimal trap, √(25+144)−√25, area-of-a-square word problem), only the
  square root (other degrees to the temat „Pierwiastki”), irrationals to the sibling „Definicja Liczby niewymiernej”, mistakes as plain text.
  Its **9 open questions for the human**: picture (none / square-with-area component / number line); table of squares 1..15; big radicands
  (√1764 via prime factors); √(−9), √0, √1 sentences; an ex6 estimate (√50); which exercise to cut first; keep the word problem; keep the
  √(9+16) pitfall here or leave it to „Wzory na pierwiastkach”; confirm only √ (no √[n]). The planner's report is not saved; re-run a plan
  subagent with the same brief if needed (prompt: plan mode, "REDO FROM SCRATCH", do not read the archived rev 3, old plan-level answers
  not binding, all standing rules apply).
- **How to resume:** ask the human first what they wanted to clarify. Then: plan phase (fresh subagent) -> their answers -> write phase.
  `author_loop.py next` will say `fix_round` for this stem because of the open change request; the write phase is a *redo*, so tell the
  write subagent to **update the existing register entry** (bump `revision` to 4, status `authored`, delete the `evaluation` block, keep
  `human_notes`, record the new decisions as `<their words> (answer to: <question>)`) instead of creating one. Then evaluate and review as usual.
- **Lessons to carry:** (1) A new box type was built on the human's remark, accepted from a preview, and rejected once it stood in a real
  document; for the next new box, show it in a real page first and keep the human's original complaint separate from any one answer to it.
  (2) Authors read gate exit codes through pipes; the author skill now says to run them unpiped, and the orchestrator still re-runs both
  gates itself every round. (3) Bulk rewording can introduce a mathematical slip (caught by a fresh evaluator): never skip re-evaluation.
  (4) Always record the question with a bare option label in `human_notes`.
- **Backlog (not scheduled):** `state/backlog.md` (migrate accepted documents to the `method` box; take the warnings out of WSKAZÓWKA boxes);
  stranded section headings (`matgraph.cls` keep-with-next + a `page_breaks` check); `number-line` tick labels use a hyphen-minus;
  duplicates in `input/sample_series.json` (ask the human); the grounding experiment (`~/projects/matura-grounding`).
- **Next step (human):** start the session, answer/clarify the plan questions for „Definicja Pierwiastka”, then continue; or pick another temat.

## Handoff — 2026-10-06 (authoring NWW/NWD, first live /author-loop, clean state)

- **What I did (this session):** Repaired 4 empty git blobs (fsck clean). Compiled the Rozkład PDF and
  confirmed the page-break policy. Authored two subtematy as ✍️ Author: „Definicja liczb naturalnych…”
  (accepted rev 2 after a fix round) and „Definicja i sposób liczenia NWW, NWD.”. Ran the first live
  `/author-loop` on NWW/NWD (rev 2 -> rev 3, PASS), then removed the §3 exponent table at the human's
  request (rev 4). Committed the register each time (latest `b93f8af`).
- **State of verification:** `make check` (160 tests) + `make qa` (20 tests) green; F00–F16 passing; register
  valid: 2 accepted, 1 authored (NWW/NWD rev 4), 17 not started. Working tree clean.
- **Not done / risk:** NWW/NWD rev 4 has **no independent evaluation yet** (the previous PASS was rev 3).
  This session wrote its first draft, so it cannot grade or accept it. `build/` artifacts are gitignored
  (not backed up by git). Open question for later: the `/author-loop` stem must not have a trailing `.`.
- **Also (from the session that built the loop):** `/author-loop` (F16) and the docs refresh are
  committed. The human's "Accept as it is" given against NWW/NWD **rev 2 was not recorded**: that
  revision is superseded and acceptance is only valid for an evaluated PASS revision. Two sessions
  edited the register in parallel today, so re-read `state/subtemat-register.json` and `git log`
  before writing to it, and chain shell steps that follow a Python edit with `&&` (a failed edit
  once let a later `cat >>` append a false "Accept" section to the NWW/NWD report; removed). Only
  unit-tested so far: the loop's multi-round path, the `needs-human` stop and the digest-mismatch stop.
  Backlog: outer loop across subtematy; sidecar check strength (NWW/NWD ex3 checks one example);
  more `/compare-blocks` rounds (2 / 8 golden); the grounding experiment waits on the human's CKE
  task set (`~/projects/matura-grounding`).
- **Next step (human):** fresh session -> `/evaluate liczby-naturalne-i-calkowite/definicja-i-sposob-liczenia-nww-nwd`
  (its §8 review records acceptance). Then pick the next subtemat (e.g. Potęgi) or run `/compare-blocks`
  for a new temat.

## Handoff — 2026-10-02 (state audit, doc tidy, subsection fix, grounding-test idea)

- **What I did (this session):** Develop-mode state audit (`make all` green, F00–F12 passing,
  0 open diagram requests). Discussed Tier 2 and the value of `/evaluate`: rev 1 caught real
  clarity/format/language defects the machine gates missed, but revs 2–5 were driven mainly by the
  human-review notes. Tidied stale docs (`requirements.md` §10, `STARTUP_CHECKLIST.md`). **Fixed
  `matgraph.cls` `\subsection`**: the marker was the label of an unnumbered heading, so titlesec
  dropped it; it is now the before-title code, SemiBold, primary ink. Goldens unchanged; the
  reference doc's render changes intentionally (compiles + QA pass, not compared page by page).
- **State of verification:** `make all` green after the fix; all committed (`3b475dd`, `a3d6c26`).
- **Human status:** Rozkład na czynniki pierwsze (rev 5, evaluated PASS) is **not accepted**; the
  human is still unsatisfied. Next human step: `/evaluate
  liczby-naturalne-i-calkowite/rozklad-na-czynniki-pierwsze review` in a fresh session to record
  why (→ change requests → fix round). Don't author subtemat 2 before that.
- **Side experiment (outside this repo):** `~/projects/matura-grounding/` (own git, `f9023fe`).
  A "student" subagent solves real CKE matura tasks citing only the PDF; a checker subagent flags
  unsupported steps → a gap list. It tests whether the PDF is sufficient, not simulated learning.
  README + `prompts/student.md` + `prompts/checker.md` written. **Blocked on:** the human supplying
  ~10 CKE podstawowa tasks (factorization/divisors/primes) with official answers. Do not use the
  `input/*.json` MCQs as the test set (leakage). Then run the pilot on Rozkład rev 5 (×3 per task +
  truncated-document negative control).
- **Develop backlog:** orchestration loop; Tier-2 registry double compile; sidecar check strength
  (e.g. primality of factors, minimality); later idea: measure whether standing rules cut fix
  rounds on subtemat 2.

## Handoff — 2026-09-03 (subtemat progress register)

- **What I did (this session):** Session-start read + both gates re-verified green, then built the
  **subtemat progress register** (F10) at the user's request: `state/subtemat-register.json`
  (system-of-record for *content* progress: authored / evaluated_pass / evaluated_fail, with
  not-started derived from `input/*.json`), `src/mathpdf/qa/subtemat_register.py` (validation +
  curriculum cross-check + coverage join), `src/mathpdf/naming.py` (the slug contract made
  executable — the register derives and re-checks each `stem`), `scripts/subtemat_register.py` +
  **`make progress`**, and 23 engineering tests. Wired the register into **both role skills**
  (author §7 files `authored`; evaluator §7 files the verdict) and into the docs
  (authoring-workflow contract, architecture, README, CLAUDE.md, STARTUP).
- **State of verification:** `make check` + `make qa` green; features **F00–F10** all `passing`
  with their commands actually run. `make progress`: 17 subtematy, all *not started*.
- **In progress / next:** nothing half-done. The next step is unchanged and is an **Author-mode**
  session: author the first real subtemat with `/author-subtemat` (`input/funkcja_liniowa_series.json`
  is validated and the `line-graph` component now exists), then `/evaluate` it in a fresh session.
  That run will also be the register's first real exercise end to end. Remaining Develop items:
  the orchestration *loop* (the per-subtemat status half is now done), `matgraph.cls` fixes as hit,
  and `verify.py --tier content` still not wired into `make qa` (accepted duplication).

## Handoff — 2026-07-12 (verifier + roles + demand queue + audit)

- **What I did (this session):** Built the **SymPy answer-verifier** (F07,
  `qa/verify_answers.py` + runner, wired into `make qa`); the **`/evaluate` skill** (independent
  checker, F08) + rubric language dimension; a **role-skill clarity pass** (output-naming slug
  rule, `% answers: exN` id linkage, correct per-artifact gate commands, sibling-PDF placement
  fix in `qa/compile.py`); the **README human manual**; the **Funkcja liniowa test series**; the
  **diagram demand queue** (F09, `state/diagram-requests.json` + validation) and served
  **req-001** through it → third component **`line-graph`** (golden-registered, no regressions).
  Finished with a **harness audit**: all 10 feature commands re-run green (both tiers via
  `scripts/verify.py`), registry↔`.sty` consistent, no unmarked tests; fixed found drift
  (CLAUDE.md placeholder claims, architecture.md stale "planned/to-settle" items, F00–F08→F09
  ranges), widened mypy to `src+scripts+tests` (F02 now literally true), added lualatex to F00 +
  init.sh, brought init.sh's Tier-2 step up to the full `make qa` gate.
- **State of verification:** `make check` + `make qa` green; features **F00–F09** all `passing`
  with their commands actually run.
- **In progress / not finished:** No subtemat authored yet — the whole authoring loop is built
  but unexercised end-to-end.
- **Blocked:** Nothing.
- **Next action:** ✍️ `/author-subtemat` on a Funkcja liniowa subtemat (fresh session; all six
  now unblocked incl. graph ones via `line-graph`), then 🔎 `/evaluate` it in another fresh
  session — the first full exercise of author → verify → evaluate.

## Handoff — 2026-07-11 (pivot: generation via Claude Code)

- **What I did (this session):** Split `matgraph.cls` → `.cls` + `matgraph-diagrams.sty`; built the
  diagram **registry** + 2 components (**number-line**, **parabola**, minimalist style, golden
  renders); built the **Tier-2 LuaLaTeX QA path** (compile + structural + house-style + golden) =
  **F06**. Then a **major pivot**: generation is now **human-supervised Claude Code** via the
  `/author-subtemat` skill (`.claude/skills/`), not an external LLM API — hybrid output (`.tex` +
  machine-checkable answers sidecar). Reconciled requirements/architecture/DoD/CLAUDE.md. Also
  rewrote `README.md` around **two session modes** (Develop vs Author) and added a mode-selection
  step to `CLAUDE.md` so the agent takes the author hat on `/author-subtemat` and doesn't default
  into engineering.
- **State of verification:** `make check` = pass, `make qa` = pass. Features **F00–F06** passing.
- **In progress / not finished:** The **answer-verifier** is not built yet — the sidecar contract
  exists (`docs/authoring-workflow.md`) but nothing re-derives it. No subtemat authored yet.
- **Blocked:** Nothing. `sympy` is not yet installed (the verifier needs it).
- **Next action:** Build `src/mathpdf/qa/verify_answers.py` (+ `sympy` dep + a `scripts/` runner +
  tests) that reads a `<subtemat>.answers.json` and re-derives each `answer_check`
  (sympy_equiv / numeric / set_equiv / equation_solutions), reporting failures + `unverifiable`.
  Add it as a `content` feature. Then optionally the `/evaluate` skill; then author a real subtemat.
- **Commit:** see latest on `main`. Read order: `STARTUP_CHECKLIST.md` → `state/PROGRESS.md` →
  `docs/authoring-workflow.md` → `docs/requirements.md`.

## Handoff — 2026-07-11

- **What I did:** Set up the harness (5 subsystems + feature list + init phase); gathered
  requirements v1 for the Polish matura math-PDF pipeline; built **F05 input validation**
  (`src/mathpdf/input/`); adopted the user's **MatGraph** class (`matgraph.cls`) as the house
  style and verified it renders end-to-end with LuaLaTeX.
- **State of verification:** `make check` = pass, `make qa` = pass. Features F00–F05 passing.
- **Feature list changes:** F05 added and passing (input validation). F00–F04 from init phase.
- **In progress / not finished:** Pipeline generate/render/QA-lualatex stages not built yet.
  Requirements §10 has a couple of minor open items; `matgraph.cls` is "mostly right" per the
  user — fix imperfect bits as encountered (candidates: empty header/footer + page numbers,
  unused `proof` env, `plot` caption styling).
- **Blocked:** Nothing blocking. Decisions all captured in `docs/`.
- **Next action:** Design the **generator↔QA contract** — how the generator emits each invented
  exercise as a MatGraph `problem`/`solution` AND in a machine-verifiable form (computable
  expression + expected answer the SymPy check re-derives). Then build the generate stage and a
  **LuaLaTeX** path in `src/mathpdf/qa/compile.py` so MatGraph docs can be gated by Tier 2.
- **Commit:** `1446f22` (clean checkpoint). Read order for context: `STARTUP_CHECKLIST.md` →
  `state/PROGRESS.md` → `docs/requirements.md` → `docs/architecture.md`.
