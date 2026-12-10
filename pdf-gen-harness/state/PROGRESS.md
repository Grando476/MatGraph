# PROGRESS

> Cross-session memory. **Read at session start, update before session end.** Keep the file short:
> *Current status* is rewritten when it changes; the *Log* keeps only the **latest 4 entries**
> (newest on top). When you add an entry, move the oldest one verbatim to
> `docs/history/progress-log.md`. Facts only: what changed, what is verified, what is next, what is blocked.

## Current status (2026-10-24)

- **Phase:** pipeline built and in production use. Features **F00-F18 `passing`** (`state/feature_list.json`); `make check` and `make qa` green.
- **Process:** `docs/PIPELINE.md` (one page: generate with `/author-loop`, evaluate, accept with `/evaluate <stem> review`, improve with `/compare-blocks`, share with `make kit`).
  Generation is human-supervised Claude Code, no LLM API (`docs/authoring-workflow.md`). Engine LuaLaTeX, theme neobrutalist.
- **Content** (`make progress`): detail edition **26 / 35** accepted (9 not started); lite edition **31 / 35** accepted (4 not started: Układ współrzędnych).
  Complete tematy in lite: all except Układ współrzędnych; detail still missing: Potęgi nie-całkowite (3), Układ współrzędnych (4), Kombinatoryka (2).
- **Quality loop:** golden blocks **6 / 8** (`make golden`); one lite golden document.
- **Diagram library:** the shared **MatGraph library v1.0.0** (own repo, submodule `vendor/matgraph`, `docs/library-sync.md`), 6 components (number-line, parabola, line-graph, venn, nested-sets, split-set). Demand queue: `req-006` (tree of possibilities) open, needs variants
  shown to the human first (earlier tree/pair components were rejected).
- **Next:** lite Układ współrzędnych (check registry and queue for needed components), detail Kombinatoryka, repo cleanup list (see the 2026-10-24 entry),
  standing-rule candidates still unconfirmed (`docs/history/`, 2026-10-10 entries).
- **Known defects, not scheduled:** `page_breaks` gate misses a heading stranded at a page bottom; lite documents sit at the 4-page edge; `qa_report` leaves loose PDFs in `build/`.
  Distant TODOs: `state/backlog.md`.

## Log (latest 4 entries; older: `docs/history/progress-log.md`)

### 2026-10-24 (later) — MatGraph library split into its own repo (shared with the friend's project)
- Human request: the friend's exercise generator uses the same diagrams and the friend's improvements must reach this project too, so the library needs two-way sync.
- Done: new repository **`matgraph`** (`~/projects/matgraph`, local for now, tag **v1.0.0**) holding `matgraph.cls`, `matgraph-diagrams.sty`, fonts, `registry.json`
  (was `state/diagram-registry.json`), reference samples + goldens, kit generator, `VERSION`, `CHANGELOG.md`, `CONTRIBUTING.md`, `docs/SYNC.md`, `docs/library-growth.md`
  (was the strategy in `docs/diagram-library.md`) and its own gate `tools/check.py` (stdlib; registry completeness, samples byte-identical to goldens, kit compiles).
  This repo includes it as the **git submodule `vendor/matgraph`** (pinned commit); removed `src/mathpdf/render/assets`, `samples/diagrams`, `state/diagram-registry.json`,
  `kit/`, `scripts/build_kit.py`, `scripts/regen_goldens.py`, `tests/content/test_kit.py` (moved). `mathpdf.render.ASSETS_DIR/REGISTRY_PATH` point into the submodule;
  `qa_diagrams.py` runs with `repo_root=vendor/matgraph`; `make library|kit|library-check|library-goldens`; `init.sh` fetches the submodule; QA stops with a clear message
  if it is missing. New docs: `docs/library-sync.md` (take a version in, send a change back, MAJOR bumps, conflicts, publishing), `docs/diagram-library.md` rewritten
  (harness side: demand queue, closing a request only after the pin contains the component), PIPELINE §7, README, CLAUDE.md. New feature **F18** (`passing`).
- The new library gate found a latent registry inconsistency (`\mgnlrow` listed as a public command without a signature): it is an internal helper, now `provides.internal`.
- Renders unchanged: all 6 goldens byte-identical after the move.
- Defaults I chose (human did not answer): library is **local** (`.gitmodules` points at the path; publish and `git submodule set-url` to share it), **submodule** not subtree,
  merge rights **both owners** with the other side reviewing. Change any of them in `docs/library-sync.md` §5 and `CONTRIBUTING.md`.
- Not done: the library has no remote yet, so the friend cannot pull it until it is published; history of the moved files stays in this repo (the library starts at v1.0.0);
  `.claude/settings.local.json` still has old paths in two allowed-command lines (local file, harmless).
- Verified: `make check` + `make qa` green (23 content tests), `make library-check` OK, `make kit` builds `vendor/matgraph/dist/matgraph-kit-1.0.0.zip`.
- Next: publish the library (decide host), give the friend access, then repeat the cleanup list (examples folders, content in `build/`, `AGENTS.md`).

### 2026-10-24 — Lite „Metody zliczania” accepted; pipeline guide, diagram kit, state split
- Content: lite **Metody zliczania** accepted at rev 6 (three change requests of rev 4 closed by the rev bump; no opinions, no standing rules). Register now:
  detail 26 accepted / 9 not started; **lite 31 accepted, 4 not started** (all Układ współrzędnych).
- Docs (human request: make the repo structured, clear to present, repeatable): new **`docs/PIPELINE.md`** (generate, evaluate, accept, improve, maintain, share on one
  page; every step has command, input, output, gate, state written); `README.md` cut from 241 to about 75 lines and points to it; link added to `CLAUDE.md`.
- **MatGraph kit** (human: a friend generating exercises will use the diagrams, for humans and other agents): `make kit` builds `dist/matgraph-kit/` + `.zip` (gitignored),
  self-contained: class, diagram package, fonts, `DIAGRAMS.md` (generated from `state/diagram-registry.json`: when to use, every command, snippet, picture),
  `AGENT_GUIDE.md`, `starter.tex`, `examples/`, `build.sh`. Hand-written parts in `kit/`, generator `scripts/build_kit.py`, test `tests/content/test_kit.py` (documents
  every registered command; starter and all 6 examples compile inside the kit). Chosen by the human: LaTeX use, separate folder.
- State split (this entry): the log was a 1,000-line diary. `state/PROGRESS.md` now holds **Current status + the latest entries only**; older entries moved verbatim to
  `docs/history/progress-log.md`, older handoffs to `docs/history/session-handoffs.md`. Rotation rule added to `state/clean-state-checklist.md`.
- Open: registry summaries still say teal/charcoal while the neobrutalist theme renders pink (copied into the kit's `DIAGRAMS.md`); the kit's TeX package list was checked
  only on this machine; the kit does not carry the SymPy answer check.
- Verified: `make check` + `make qa` green (`make qa`: 25 content tests, incl. the 2 new kit tests).
- Next: the rest of the cleanup list (one canonical examples area instead of `good_examples/` / `golden_*` / `archive/`; content stays in gitignored `build/`: decide whether to
  commit accepted documents; merge `AGENTS.md` into `CLAUDE.md`; remove `matgraph.cls:Zone.Identifier`); lite Układ współrzędnych (4); `req-006`.

### 2026-10-18 (evening) — Lite: 13 more documents accepted (30 / 35); Wartość bezwzględna, Podstawy statystyki, Pierwiastki, Logarytmy, Kombinatoryka (new temat) started
- Via `/author-loop --lite`, plan approval relayed and the human's choices recorded as `decision` notes: Definicja logarytmu, Dodawanie i odejmowanie logarytmów, Potęga w logarytmie,
  Pierwiastki stopnia parzystego and nieparzystego (rev 1), Wzory na pierwiastkach (rev 1), Wyciąganie niewymierności (rev 2: the human wanted the actual factor-pulling added
  and the title without "(pojedyncze)"), Średnia arytmetyczna i ważona (rev 4: x in the missing-element equation, grades for the weighted mean, real tables),
  Procenty i punkty procentowe (rev 4: no definition of the percentage point, a short warning with a party-support example), Mediana i dominanta (rev 3: repeated examples
  and the frequency-table section cut at the human's request, current form waived after a FAIL), Definicja wartości bezwzględnej (rev 1), Szacowanie wartości i opuszczanie
  znaku (rev 3: number line removed from section 1), Podstawy kombinatoryki (rev 2: real-life example for the symbol Newtona).
  Tematy complete in lite: Logarytmy, Pierwiastki, Podstawy statystyki, Wartość bezwzględna.
- New input `input/kombinatoryka.json` (temat Kombinatoryka: Podstawy kombinatoryki, Metody zliczania; **untracked until this commit**). Register now covers **35 subtematy**:
  detail 26 accepted / 9 not started; lite **30 accepted, 1 in progress, 4 not started**.
- **Awaiting the human:** lite „Metody zliczania” (`kombinatoryka/metody-zliczania/lite/metody-zliczania`), rev 4 evaluated PASS after two fix rounds (the human's
  request: better explained examples); the human answered "Decide later" at review. Run `/evaluate kombinatoryka/metody-zliczania/lite/metody-zliczania review`.
- **Diagram demand queue:** `req-006` open: tree of possibilities (drzewko możliwości), filed during Podstawy kombinatoryki at the human's request, not built. The two earlier
  tree/pair components (req-002, req-003) were rejected by the human, so a new design must be shown (Compare mode) before it is adopted.
- Process notes: (1) a revision whose evaluator misread the human's cut request (Mediana i dominanta: the evaluator took "last exercise" as ex5 and the dice tally as
  the frequency table) was settled by recording the human's "Aktualna forma jest okej" as three `decision` notes (Finding 1-3 waived) and re-evaluating the unchanged
  revision, which then passed. (2) Authors cut unrequested content to fit 4 pages (C(6,2) example in Podstawy kombinatoryki, a computation line in Procenty, a sentence in
  Metody zliczania); each was flagged and accepted. (3) An orchestrator wrongly accepted the phrase "dzielenie przez większą liczbę" as the wrong base in a plan
  (Procenty); the evaluator caught it as a false rule in rev 2, fixed in rev 3. (4) One evaluator did not open page 1; later evaluator prompts say to read every page.
- Verified: `make check` + `make qa` (see the commit that carries this entry).
- Next: finish the lite edition with Układ współrzędnych (4: Punkty i płaszczyzna, Odcinek, Figury, Podstawowe przekształcenia; likely needs diagram components, check
  the registry and the demand queue first), review „Metody zliczania”, decide on `req-006`; then detail for Kombinatoryka and the 7 detail subtematy not started.

### 2026-10-18 (later) — Lite: 7 more documents accepted (17 / 33); Wymierne, Niewymierne, Potęgi nie-całkowite complete
- Via `/author-loop --lite`, each with plan approval relayed verbatim and the human's choices recorded as `decision` notes: Zamiana pierwiastków na potęgi
  (rev 3; human change requests: drop a repeated example, formula into a `definition` box), Potęgi o wykładniku wymiernym (rev 1; `method` box chosen for the
  method), Potęgi o wykładniku rzeczywistym (rev 1), Definicja liczb wymiernych (rev 3; rev 1 FAIL on a false rule for decimals with a non-zero whole part, rev 2
  FAIL on equations mid-sentence), Działania na liczbach wymiernych (rev 1), Definicja Pierwiastka (rev 2; rev 1 FAIL on a stranded paragraph), Definicja Liczby
  niewymiernej (rev 2; rev 1 FAIL on a false rule about roots of non-natural radicands, fixed by restricting the rule to natural radicands).
  Earlier today: lite NWW i NWD accepted (rev 4). Lite register: **17 accepted, 16 not started**. Tematy complete in lite: Liczby naturalne i całkowite,
  Potęgi całkowite, Zbiory, Potęgi nie-całkowite, Liczby wymierne, Liczby niewymierne.
- Standing rule merged (2026-10-05 rule): after a lettered rule give a number example, unless the introduction already showed that same example.
- Process notes: (1) one evaluator reported PASS without writing §7 (NWW i NWD rev 3), re-run with the §7 duty; later evaluator prompts carry it and it held.
  (2) A register write by an evaluator was silently overwritten once (Liczby wymierne rev 3); checked the file against the last commit: nothing lost.
  (3) Authors cut content to fit 4 pages without being asked (NWW i NWD); the author of Liczby niewymierne dropped the 0,25 and 9/4 examples as the fix for a
  false rule (flagged to the human). (4) Several times the human answered "tak" to an either/or question; the orchestrator took the named next subtemat.
- Verified: `make check` + `make qa` green at commit time.
- Next: lite for Logarytmy (3), Pierwiastki (4), Podstawy statystyki (3), Układ współrzędnych (4), Wartość bezwzględna (2).
