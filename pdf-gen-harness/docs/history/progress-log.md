# Progress log (history)

> Entries moved verbatim from `state/PROGRESS.md` when they fell out of its latest-4 window.
> Newest first. Read-only record: do not edit; add new entries to `state/PROGRESS.md`.

### 2026-10-18 — Lite: NWW i NWD accepted (rev 4), Liczby naturalne i całkowite lite 3 / 3; `/author-loop` starts the review by itself
- Via `/author-loop --lite`: lite NWW i NWD got two human change requests at review. Rev 1 -> (1) develop the factorisation method in a `method` box, drop the trivial
  `method` of section 2, say that listing works for small numbers -> rev 2 FAIL (5 pages) -> rev 3 PASS (4 pages, exercises cut to 3) -> (2) split the
  factorisation into separate NWD and NWW sections -> rev 4 PASS -> **accepted rev 4**. Lite register: **10 accepted, 23 not started** (Zbiory 3, Potęgi całkowite 4, Liczby naturalne 3).
- Develop: `/author-loop` no longer asks whether to run the review; it invokes `/evaluate <stem> review` itself after PASS, and also after an escalation if the
  current revision has a valid evaluation (skill steps 5 and 6, `docs/loop-engineering.md`, README, F17 text, test `test_loop_skill_starts_the_review_by_itself`).
- Process notes: (1) the evaluator once more reported PASS in its message without writing §7 to the register (rev 3); re-run with the §7 duty spelled out, as before.
  (2) To fit 4 pages authors removed content the human had not asked to cut (two exercises, a check line, the old section 1); flagged to the human, who accepted.
  (3) The register file was rewritten with slightly different formatting by a subagent (diff noise only).
- Verified: `make check` + `make qa` (see commit).
- Next: lite for the remaining tematy (Zamiana pierwiastków na potęgi is the next not-started per `make progress`), or the detail subtematy still missing.

### 2026-10-16 — Lite edition: Zbiory complete (3 / 3), Liczby naturalne i całkowite 2 / 3 accepted, 1 awaiting acceptance
- Via `/author-loop --lite`: **Działania na Przedziałach** (rev 2 accepted; rev 1 failed on a stranded heading and 5 pages), **Rozkład na czynniki
  pierwsze** (rev 2 accepted; no factor tree, ladder only), **Liczby całkowite i podzielność** (rev 8 accepted; 3 human change-request rounds: nested-sets
  picture, a deleted sentence, an example for every divisibility rule, then a short title, then clearer examples for 3 and 4; the author also had to
  fight 5 pages vs the 4-page lite target), **NWW i NWD** (rev 1 evaluated PASS, 4 pages; the human chose „Decide later", so it is **awaiting
  acceptance**). Lite register: **9 accepted, 1 awaiting acceptance, 23 not started**.
- **New standing rule (2026-10-16):** keep document titles short; never copy a long subtemat name into the heading (`state/author-preferences.md`).
- Process notes: (1) once more an evaluator reported PASS in its message without writing §7 to the register (Liczby całkowite rev 3); the
  orchestrator noticed from `author_loop.py next` and re-ran the evaluator with the §7 duty spelled out; later evaluator prompts always carry it.
  (2) Several times the review answers arrived as a bare button („Request changes”, „I have a remark”) without text; the orchestrator asked for the
  words and recorded nothing until they came. (3) A shorter title changed page 1's room and pushed the document to 5 pages (fix needed, no
  manual `\newpage`). (4) An author cut a paragraph for space that the human had not asked to cut; it was flagged to the human at review.
  (5) The evaluator once flagged `\mathbb{C}` vs `\mathbb{Z}` for the integers; the author used `\mathbb{Z}` in the end (the plan had said C); not
  raised by the human.
- Not done: nothing committed from the lite documents themselves (`build/` is gitignored); no new lite golden documents; no Develop work.
- Verified: `make check` exit 0 (F00-F17 passing), `make qa` exit 0 (23 content tests), register valid.
- Next: accept „NWW i NWD” (lite) via `/evaluate liczby-naturalne-i-calkowite/definicja-i-sposob-liczenia-nww-nwd/lite/definicja-i-sposob-liczenia-nww-nwd review`;
  then lite for Podstawy statystyki, Pierwiastki, Logarytmy and the other tematy, or the two „Wyciąganie niewymierności” detail subtematy.

### 2026-10-15 (evening) — Lite edition: temat Zbiory 2 / 3; `number-line` gets a jump arrow
- Via `/author-loop --lite`: Działania na Zbiorach (rev 1 accepted, 3 Venn pictures, 3 exercises) and Oś liczbowa (rev 2 accepted). Lite register:
  **6 accepted, 27 not started** (Potęgi całkowite 4 / 4, Zbiory 2 / 3). „Działania na Przedziałach” (lite) is next.
- Oś liczbowa rev 1 got three change requests; one needed a new capability, so Develop in the same console: **`\mgnljump{x1}{x2}{label}`**
  in `number-line` (an arrow arcing above the axis for a MOVE of a point; both directions), used with empty `\mgnlpoint{x}{}` labels because
  the arc lands on the dots. Sample extended (2 plots), golden regenerated (only `number-line` changed, looked at), registry + author skill
  updated. The first draft of the arrow crossed the point labels; fixed before the author used it.
- The human also removed the interval section from Oś liczbowa (it belongs to „Działania na Przedziałach”) and a misleading comparison
  sentence. No new standing rules this part.
- Process notes: (1) the planner subagent glanced at one line of the detail register entry (not the document); harmless but noted.
  (2) When a human remark is ambiguous („rzadziej niż co rok”) it was put to them as a question first (answered earlier today).
- Verified: `make check` exit 0 (F00-F17 passing), `make qa` exit 0, register valid.

### 2026-10-15 (later) — Lite edition: whole temat Potęgi o wykładniku całkowitym (4 / 4 accepted)
- Via `/author-loop --lite`: Notacja wykładnicza (rev 1, accepted, 5 exercises by the human's choice), Wzory na potęgach (rev 4 accepted:
  formulas in `definition` boxes, section 5 „Wspólna podstawa” explicitly without a box; one FAIL for equations mid-sentence), Lokaty
  (rev 2 accepted: the human found page 3 empty and no formula for interest added more often than once a year; section 4 +
  ex6 added, the human chose „częściej niż raz w roku”). Lite register: **4 accepted, 29 not started**.
- New standing rule: in the lite edition every main formula or rule goes in a `definition` box (skill lite section updated).
- Process notes: (1) the evaluator once reported PASS without recording §7 in the register; the orchestrator re-ran it with the §7 duty
  spelled out (the loop prompt now always says it). (2) A plan the human "approved" before it reached them was not treated as approval
  (shown again, asked again). (3) Pasted PDF text arrives with run-together words; the note keeps it verbatim where possible and the
  fix prompt names the place; one note had its maths cleaned (flagged to the human).
- Not done: no new lite golden documents beyond the first (needs the human's yes); other tematy have no lite yet.
- Verified: `make check` exit 0 (F00-F17 passing), `make qa` exit 0 (23 content tests); register valid.

### 2026-10-15 — Lite edition: very simplified PDF per subtemat; new build layout; first lite accepted
- Human request: every subtemat also gets a very simplified PDF (minimum to understand, no rigorous definitions). Decisions: one per subtemat,
  written from scratch independently of the full edition, idea + 1 example + 1-2 exercises per section. Design: `docs/lite-version.md`,
  requirements §3a.
- **New build layout (human):** `build/<temat>/<subtemat>/detail/<subtemat>.*` (full) and `.../lite/<subtemat>.*`. `naming.stem_for(..., edition)`,
  register stems are now the artifact stem; all 26 existing documents moved to `detail/` and their register stems/report paths rewritten.
  `author_loop.py next|digest --edition lite`, register `edition`, `make progress` prints a lite summary. Skills: author "Lite edition" section,
  `/author-loop --lite`, evaluate + rubric "Lite edition" section.
- **First lite document:** `potegi-o-wykladniku-calkowitym/definicja-potegi-o-wykladniku-naturalnym` accepted at rev 8 after 7 rounds of human
  change requests (no story opener; intermediate step where minus signs pair up; (5/2)^2 vs 5^2/2; decimals in their own section; no
  „Wersja skrócona” in the title; „Częsty błąd” section added then removed; equations never mid-sentence). 3 standing rules added; the title
  marker was dropped from skill/rubric/docs. Snapshot saved as the first **lite golden document** (`golden_documents/lite/`, test
  `test_golden_documents.py`).
- Process notes: (1) an evaluator twice reported PASS without writing §7 to the register; re-run with the §7 duty spelled out: strengthen the
  loop prompt. (2) The human's pasted text from the PDF has words run together; recorded verbatim, the fix prompt names the place.
- Next: lite for the remaining 3 subtematy of Potęgi o wykladniku całkowitym (Notacja wykładnicza, Wzory na potęgach, Lokaty), then other tematy.
- Verified: `make check` green (169 tests); `make qa` exit 0 (23 content tests).

### 2026-10-10 (night) — Mediana i dominanta accepted rev 3; Podstawy statystyki complete
- Human change request on rev 1 (section 7 „Którą miarę wybrać”: first say that in tasks and on the matura you use the measure the task asks
  for, real-life rules second) -> `/author-loop`: rev 2 -> FAIL (section 7 list split, nearly empty page 10) -> rev 3 (also removed the redundant
  WSKAZÓWKA and the cross-document reference in section 6) -> PASS -> **accepted rev 3**, no new opinions or rules. 2 of 3 fix rounds used.
- Register: **26 accepted, 7 not started** (33 subtematy). Podstawy statystyki 3/3 accepted.
- Verified: register valid, `test_human_review.py` 18 passed, `make check` green earlier today; `make qa` was green at the start of this session
  (only state and one build document changed since; the document was gated by its own `qa_report.py`/`verify_answers.py` runs, exit 0).
- Handoff: `state/session-handoff.md` (evening block) lists Mediana as awaiting acceptance; it is accepted now.

### 2026-10-10 (evening) — Temat Pierwiastki complete; Podstawy statystyki 2 accepted, 1 awaiting acceptance (state commit)
- **Pierwiastki (4, all accepted):** stopnia parzystego (rev 1), stopnia nieparzystego (rev 1), wzory na pierwiastkach mnożenie/dzielenie (rev 1),
  wyciąganie niewymierności pojedyncze (rev 3). Plan decisions recorded as `decision` notes (e.g. √(xⁿ)=|x| stays in the even-root document, one
  number line each in the even/odd documents, root-of-root omitted). The human's one change request (rev 2): delete the closing sentence that
  pointed to the „Potęgi o wykładniku nie-całkowitym” temat; done in the fix round, accepted rev 3.
- **Podstawy statystyki:** Średnia arytmetyczna i ważona accepted rev 4 (human change request on rev 2: the topic is everyday, add practical
  introductory examples before the definition in each section; this replaces „theorem before example” for such documents). Procenty i punkty
  procentowe accepted rev 2. Mediana i dominanta: rev 1, evaluated PASS, **awaiting the human's acceptance** (the human's plan comment: do not copy
  the format of the previous subtemat).
- **New standing rule** (`state/author-preferences.md`, 2026-10-10): everyday-topic subtematy open each section with a short practical example
  from daily life before the definition/formula; explicit exception to the 2026-10-08 „theorem first” rule.
- **Register:** **25 accepted, 1 passed (awaiting acceptance), 7 not started** (33 subtematy). The previous handoff counted 19 accepted; +4 Pierwiastki,
  +2 Statystyki (Średnia, Procenty) = 25.
- **Process failure, now fixed:** the previous session ended without updating PROGRESS.md / the handoff and left the register and preferences
  uncommitted. Caught by the human at the start of the next session; this entry and the handoff close it.
- Verified: `make check` exit 0 (164 passed, F00-F17 passing); `make qa` exit 0 (23 content tests; one unverifiable-proof WARN, human-review
  item); `make progress` consistent with the register. The build documents themselves were gated by their own `qa_report.py` runs in the loop.
- Next: accept Mediana i Dominanta; then Potęgi o wykładniku nie-całkowitym (3), Układ współrzędnych (4); 2 golden slots left (6 / 8).

### 2026-10-10 (later) — Temat Logarytmy complete: dodawanie/odejmowanie rewritten (rev 4), wyciaganie potegi accepted (rev 2)
- **Wzory na Logarytmy - Dodawanie i Odejmowanie:** the human asked to author it again from scratch. Rev 2 (evaluated PASS, never accepted) archived in
  `archive/logarytmy/wzory-na-logarytmy-dodawanie-i-odejmowanie/rev2/`, build files removed, fresh plan (human: approve, sections 3 and 4 separate,
  section 1 = golden block `suma-logarytmow` unchanged). Write rev 3 -> evaluator FAIL (ex4 split / page 5 gap; baseless claim in the golden text
  „dla żadnej z tych podstaw”; unclear distractor D comment) -> fix round 1 (rev 4) -> PASS -> **accepted rev 4**, no opinions, no new rules.
- **Golden block corrected:** the evaluator's finding 2 was a mathematical imprecision in the golden block itself. The human said yes to correcting it
  there too; I mirrored the exact corrected sentence (author's wording, checked `log_3 72 ≠ 5`) into `golden_blocks/logarytmy/.../suma-logarytmow.tex`.
  Golden count unchanged (6 / 8).
- **Wzory na Logarytmy - Wyciąganie potęgi z podstawy i liczby logarytmowanej:** first authoring via `/author-loop`: plan -> human approved and chose
  (a) the power-in-the-base case included WITH its own exercise (the plan had recommended no exercise), (b) the fraction case as its own section and
  exercise. Write rev 1 (5 sections, 5 MCQ exercises, no diagrams) -> FAIL (an example before the theorem repeated in „Na liczbach”, against the
  standing rule) -> fix round 1 (rev 2) -> PASS -> **accepted rev 2**, no opinions, no new rules. Register: **19 accepted, 14 not started**.
- Process notes: (1) the fix-round prompt is normally the fixed prompt only; when the human's answer changes what the author may do (here: lifting
  „unchanged” for one sentence) I passed it verbatim so the author records it as a `decision` note. (2) The golden-file mirror edit was the one place
  the orchestrator touched content; it copied the author's exact sentence and left the document alone, so the independence guard still held.
  (3) The plan's ex numbering differs from document order once a section is inserted (the base case became ex4); ids follow document order.
- Open: standing-rule candidate „do not justify what the reader does not need” (from the `suma-logarytmow` round 3) was not confirmed; the
  „introduce a concept factually” candidate from the previous handoff is also still open. Known layout notes only (pages 25-35% empty mid-document).
- Next: Pierwiastki (4), Podstawy statystyki (3), Potęgi o wykładniku nie-całkowitym (3), Układ współrzędnych (4); 2 golden slots left.
- Verified: `make check` exit 0, register valid (19 accepted), `compare_blocks.py validate` OK. `make qa` was not re-run this session (only
  state, archive and one golden fragment changed; the documents were gated by their own `qa_report.py` runs, exit 0).

### 2026-10-10 — 🏆 Compare: `logarytmy/.../suma-logarytmow` rounds 2-4 → sixth golden block (6 / 8)
- Round 1 (none, 2026-10-09): no story/student question, announce "formulas first, then numbers". Round 2 had been generated but never
  recorded; found at session start and recorded (winner B, "też jest słaby"; borrow: an example where the logarithms cannot be computed
  separately but the sum can, `log_2(1/3) + log_2 24 = 3`). Round 3 (targeted revision of B, five ways to make the example after the theorem
  clear): winner A; only complaint: the proof that the single logarithms are hard to compute is unnecessary. Round 4 (the one edit, five
  placements of a plain sentence): winner **C**, promoted with tags theory, method, worked-example.
- Gotcha: `new-round` after an unrecorded round creates the next number (an empty `round-3` appeared); delete it and build the existing
  round instead. Check `ls` of the block workspace before `new-round`.
- Standing rule candidate (not confirmed by the human): do not justify what the reader does not need (here: do not prove that something is
  hard to compute; say it).
- Verified: `make check` exit 0; `compare_blocks.py validate` OK; golden 6 / 8.

### 2026-10-08 (evening) — `number-line` gets unbounded ends; `zbiory/dzialania-na-przedzialach` becomes a Compare testbed
- Human, after rev 3 PASS and rev 4 PASS (section 1 text still "too much plain text"): *„Dalej mi się nie podoba, zróbmy z tego poligon doświadczalny, zrobimy
  kilka wersji. Dodatkowo dodaj diagram przedstawiający przedział z nieskończonością.”* Rev 4 stays `evaluated_pass` with the open change request
  (rev 3 note) closed by the rev bump; the human has not accepted it.
- Develop: `number-line` end value `inf` draws an arrow (no dot) for −∞/+∞; sample gets a 4th plot (A=(−∞,3⟩, B=⟨1,+∞), A∩B), golden regenerated,
  registry (summary/signature/param_rules) and author skill updated. Other 5 goldens unchanged.
- Next: `/compare-blocks zbiory/dzialania-na-przedzialach` on the opening block(s), several variants, human picks.
- Verified: `make check` + `make qa` green.

### 2026-10-08 (later) — Headings keep with their text (class-level), Develop in the loop for `zbiory/dzialania-na-przedzialach`
- Context: the human asked to improve „Działania na przedziałach” minimally and save it as a *whole-document* golden example. Their change
  requests (intro without a question opener, interval notations as a sentence in words then the formula on its own line, `method` boxes,
  an example with ∞, ex5 not split) went to the register via `/evaluate review` (entry reopened to `evaluated_pass`, rev 1 archived in
  `archive/zbiory/dzialania-na-przedzialach/rev1/`); one standing rule added (words before the formula, each notation on its own line).
  Fix round 1 (rev 2): all requests done, gates green, but the evaluator FAILED it on layout: a stranded heading and a lead-in sentence
  separated from its figure (known machinery gap).
- Fixed in the class, with the human's yes: `\mg@headguard` (a section/subsection starts a page unless 100pt is left under it) and the line
  before a `plot` stays with it. `matgraph.cls` logs `MGHEAD kind page left moved`; `qa/pagebreaks.py` fails a stranded heading
  (`MIN_HEAD_ROOM_PT`), + engineering tests and a content probe. All 6 diagram goldens unchanged. Doc: `docs/pdf-standards.md` § Page breaks.
- Open: fix round 2 for the document (the author should drop the manual `\newpage` it added), then evaluation, the human's acceptance, and
  the **whole-document golden** (needs a small machinery change: registry + validation + author skill; not built yet).
- Verified: `make check` + `make qa` green.

### 2026-10-08 — Neobrutalist theme for the PDFs (merged into `main`)
- Why: the PDFs are shown inside a neobrutalist web app; the human pasted its CSS and asked for a coherent theme. Checkpoint first:
  tag `pre-neobrutalism` = `6444ebe` on `main` (old look: `git checkout main`).
- Decisions (human): bundle Plus Jakarta Sans, use it for body text too (math stays Pagella Math), cream page without the dot grid.
- Done: fonts bundled in `src/mathpdf/render/assets/fonts/` (static OTFs + OFL, found next to `matgraph.cls` through kpathsea);
  palette rewritten to the web tokens (all `mgColor*` names kept); boxes get a 1.6pt black frame, coloured header, 4pt hard shadow
  (`mg/shadow`); `\mgchapter` is a flat yellow slab with three pop squares; section rule black; diagram lines/axes/outlines thickened.
  `scripts/regen_goldens.py` (new) re-mints the 6 diagram goldens + registry sha256 (looked at every PNG). Docs: `docs/pdf-standards.md`
  has a token table.
- Not done / open: accepted documents were NOT re-evaluated (page breaks may shift; `definicja-liczby-niewymiernej` re-gated PASS and its
  gitignored `build/` PDF was rebuilt in the new look); set diagrams still use pink tints (could use yellow/blue pop fills);
  plots inside a `problem` are frameless (human's request). The human approved the look and asked for the merge: done.
- Verified: `make check` + `make qa` green at the end of the session (see final entry state).

### 2026-10-07 (evening) — Liczby Niewymierne / Definicja Liczby niewymiernej accepted at rev 4
- `/evaluate <stem> review`: the human chose *Accept as it is* for rev 4 (the rev 3 change request on the set picture was closed by the
  rev 4 fix round). No further opinions, no standing rules. Register: **12 accepted**, 34 not started. Report got a `## Human review` section.
- Left in Liczby Niewymierne: the two „Wyciąganie niewymierności” subtematy.
- Verified: `make check` + `make qa` green (exit 0 both); register valid; golden 2 / 8 unchanged.

### 2026-10-07 (later) — Liczby Niewymierne / Definicja Liczby niewymiernej at rev 4 (evaluated PASS, review open); `split-set` component
- First authoring via `/author-loop`: plan subagent -> human answered 3 choices separately (nested-sets picture in section 1: yes, number
  line in section 3: yes, only π not e) and approved -> write subagent rev 1 (5 sections, 4 exercises) -> FAIL (set figure left page 2 mostly
  empty; „Dwie jabłka") -> fix 1 (rev 2) FAIL (page 3 60% empty after a forced `\newpage`) -> fix 2 (rev 3, all forced `\newpage` removed) PASS.
- Human review of rev 3: *Request changes*: the set picture is wrong, irrational numbers must sit **beside** the rational ones, not around
  them (recorded as a `change_request`, their words kept). `nested-sets` (rings) and `venn` (overlap) cannot draw that, so, with the human's
  yes, a new component was built in this console (Develop): **`split-set`** (`mgsplit`, `\mgsplitset{whole|left|right}`): one frame split into
  two separate side-by-side parts. Sample `samples/diagrams/split_set.tex`, golden, registry entry (6 components now), author skill updated
  (use `split-set` for disjoint parts, `nested-sets` only for chains of inclusions). Fix round (rev 4) replaced the picture -> evaluator PASS.
- Human review of rev 4: chose *Request changes* but **did not say what** before the session ended. Nothing recorded for rev 4; the entry
  stays `evaluated_pass` rev 4, awaiting acceptance. Resume with `/evaluate liczby-niewymierne/definicja-liczby-niewymiernej review` and ask.
- Correction: Liczby Niewymierne still has two not-started subtematy („Wyciąganie niewymierności (pojedyczne)”, „Wyciąganie niewymierności”);
  earlier notes calling this subtemat the temat's last were wrong.
- Register: 11 accepted, 1 awaiting acceptance, 34 not started (46 listed, 39 distinct, see the 2026-10-06 entry).
- Verified: `make check` + `make qa` green (exit 0 both, 22 content tests).

### 2026-10-07 — Liczby Niewymierne / Definicja Pierwiastka redone and accepted at rev 6
- Plan subagent re-run from scratch (archived rev 3 not read, old answers not binding); the human approved it with all 10 defaults
  (no area-square picture, table of squares, estimating section with one number-line picture, word problem kept, square root only).
  Write subagent updated the existing register entry (rev 4, `evaluation` removed, `human_notes` kept) -> evaluator FAIL (stranded
  headings, colliding number-line labels, detached method box) -> fix round 1 (rev 5) -> FAIL (invalid "bliżej 8" reasoning in ex4,
  cramped number line) -> fix round 2 (rev 6: claim removed, number line redrawn for √6) -> PASS -> the human accepted rev 6, no opinions.
  2 of 3 fix rounds. Register: **11 accepted**; „Liczby Niewymierne” has one subtemat left („Definicja Liczby niewymiernej”).
- Orchestrator verified every round from files (digest unchanged, register valid, `next` action), as the loop requires.
- Open (unchanged): stranded headings are still worked around with a manual `\newpage` (rev 5-6 of this document); a class-level
  keep-with-next + `page_breaks` check remains a candidate Develop item.
- Verified: `make check` + `make qa` green (exit 0 both), run after acceptance.

### 2026-10-06 (late, 8) — Liczby Niewymierne started; "Definicja Pierwiastka" rejected, redo pending; session handout
- Counted the work left (from the register, deduplicated): **39 distinct subtematy in 13 tematy; 10 accepted (4 tematy), 29 left (9 tematy)**.
  The register lists 46 only because `input/sample_series.json` (11) duplicates two real exports (Pierwiastki 4, Potęgi o wykładniku
  nie-całkowitym 3). `sample_series.json` also holds "Potęgi o wykładniku całkowitym" (4), which has no database export yet;
  `funkcja_liniowa_series.json` (2 tematy, 6) is the July test series. Open question for the human: drop the 7 duplicates?
- **Liczby Niewymierne / Definicja Pierwiastka** (first of 2): plan (human: adjust = section 3 in, no new diagram, one sentence on other
  degrees) -> write rev 1 -> PASS. At review the human asked "on what basis is something a *wskazówka*?" about a box that was really a
  mistake warning. Survey: no rule defined `tip`; ~11 of 15 `tip` boxes in the documents are warnings. Built a `warning` box (3 looks
  previewed, human picked C "TYPOWY BŁĄD"), a standing rule and a backlog item; rev 2 PASS. At the next review the human said
  "Usuwamy pomysł z typowym błędem, nie podoba mi się": the **whole `warning` idea was rolled back** (class, test, docs, author skill),
  the rule amended (a mistake is ordinary text, `tip` only for a real hint), the content kept as plain text; rev 3 PASS. Then
  "I dont like it. It will be done once again" (no specific complaint): rev 3 archived in
  `archive/liczby-niewymierne/definicja-pierwiastka/rev3/`, its build files removed, a fresh from-scratch plan produced.
  The human wants to clarify the plan questions **at the start of the next session** (see `state/session-handoff.md`).
- Lesson: the new box was rejected only after it stood in a real document, although a preview PDF had been approved. For a new box type,
  put it in a real page of a real document before building the class, the skill, the rule and the backlog around it; and keep the
  rule that came from the human's *original* complaint (do not call a mistake a hint) separate from the box that was one answer to it.
- Standing rules: 14 -> 14 (the box rule was amended, not added). State: 10 accepted; "Definicja Pierwiastka" register entry is
  `evaluated_pass` rev 3 with an open change request (history kept in `human_notes`); "Definicja Liczby niewymiernej" not started.
- Verified: `make check` + `make qa` green; both gates re-run before the final commit.

### 2026-10-06 (night, 7) — Wartość bezwzględna / Szacowanie wartości i opuszczanie znaku accepted at rev 6: temat complete
- Plan (4 choices put separately: a short root estimate, ex4 cut, |a-b| as a calculation only, approve) -> write rev 1 -> FAIL
  (stranded bullet, cramped cancelling) -> rev 2 PASS -> the human requested changes three times: (1) the closing multi-bar
  section was redundant (rev 3, only for this document), (2) the number line was unnecessary and "różnica a-b" confusing (rev 4),
  (3) the plainer wording overshot: use "wartość bezwzględna" normally, no "kreski" (rev 5-6, a standing rule, 13 now). Accepted at
  rev 6. Register: 10 accepted; the whole temat is done (Definicja rev 2, Szacowanie rev 6).
- A rewording introduced a real error: the tip box said "-2,5 zostaje" although the first term flips sign. The fresh evaluator
  caught it (fix round 2). Reminder: any bulk rewording is a new chance for a mathematical slip, so the evaluator re-derives again.
- Authors still read gate exit codes through a `| tail` pipe (they report PASS lines, not real exit codes); the orchestrator re-runs
  both gates and reads `$?` itself every round. Fixed the same day: the author skill now says to run the gate commands unpiped and report the real exit code.

### 2026-10-06 (night, 6) — Wartość bezwzględna / Definicja accepted at rev 2; distance style in `number-line`
- Plan (3 questions put separately: no 4th section, |a-b| kept out, number line only) -> write rev 1 (first document with the new
  `method` box) -> evaluator PASS -> the human requested a change: interval rows draw a SET of numbers and are not the right picture
  for a distance from 0. Develop in the same console: `number-line` gained `\mgnlpoint{x}{label}` (a marked point) and
  `\mgnldist[track]{x1}{x2}{label}` (a dimension line with the length above it); sample extended, golden regenerated, registry entry
  updated (all 5 goldens pass); author skill says to use them for distances. Fix round -> rev 2 PASS -> accepted. Register: 9 accepted.
- Process fix: the evaluator noticed that my decision notes were bare option labels ("Drop it"). All 8 existing author-session
  notes now read `<their words> (answer to: <the question>)`, and both the author skill and the loop skill do this for new notes.
- Wartość bezwzględna has one more subtemat: "Szacowanie wartości i opuszczanie znaku".

### 2026-10-06 (night, 5) — New `method` box ("Metoda") in matgraph.cls
- Human: "Metoda" sections repeat across the PDFs, so give them their own frame and graphic style. Survey: the inline
  `\textbf{Metoda.}` paragraph is the common form (54 uses across documents and compare variants), plus
  `\subsection{Metoda: ...}` headings. The existing boxes (definition teal, theorem charcoal, tip mint, problem full frame)
  share one header-bar + left-rule pattern, so the new box had to be clearly different.
- Showed 3 looks on the same content (`build/preview/method-box-variants.pdf`, gitignored): A indigo card with a METODA pill
  on the top edge, B teal dashed card, C dark strip + teal rail (close to the theorem box). The human chose **A**, with
  **numbered step badges**, and to replace **only the inline paragraph** (`\subsection{Metoda: ...}` stays a heading).
- Built: `method` environment (`\begin{method}[title]`; indigo tokens `mgColorMethod`/`mgColorMethodFill`; `\mgstepbadge`;
  `enumerate` inside gets round badges; unbreakable like the other short boxes), docs/pdf-standards.md § The `method` box,
  author skill (use `method`, not a bold paragraph), content test `tests/content/test_method_box.py` (compiles, never
  splits). All 5 diagram goldens unchanged. Not retroactive: accepted documents keep their `\textbf{Metoda.}` paragraphs; the
  golden blocks are records and are left as they are.
- Verified: `make check` + `make qa` green.

### 2026-10-06 (night, 4) — Topic exports committed
- On the human's yes ("register them"), the 9 untracked `input/*.json` curriculum exports (Liczby niewymierne, Liczby wymierne,
  Logarytmy, Pierwiastki, Podstawy statystyki, Potęgi o wykładniku niecałkowitym, Układ współrzędnych, Wartość bezwzględna, Zbiory)
  are now tracked. The register's references to `input/zbiory.json` and `input/liczby_wymierne.json` resolve on a fresh clone.

### 2026-10-06 (night, 3) — Liczby Wymierne / Działania na liczbach wymiernych accepted at rev 7; notebook-style cancelling
- Flow: plan (human: approve, no mixed numbers, no diagrams) -> write rev 1 -> evaluator FAIL (formatting) -> fix -> PASS
  rev 2 -> the human requested changes three times in a row at review: (1) tables too cramped / too much in cells / negate
  a wrong intuition directly (two standing rules, rev 3-4); (2) cancelling should use strikethroughs, as a standing rule
  (rev 5-6); (3) cancelling like in student notebooks, a small replacement number after the strike (rev 7, accepted).
  Register: 8 accepted. Standing rules now 12.
- Develop in the same console, three times: `matgraph.cls` gained `cancel` (teal strike), then `\mgcancelup{old}{new}` /
  `\mgcanceldown{old}{new}` (strike + small teal number centred above/below; `\cancelto` was rejected, its labels collide with
  the neighbours). Content test `tests/content/test_cancel_command.py`; all 5 diagram goldens unchanged. The standing rule
  was replaced (with the human's yes), not duplicated; the author skill points to the macros.
- Lessons: (a) an author used `\cancelto` where the rule said `\cancel`; the evaluator caught the collisions, and my own look
  at the page confirmed it before the evaluator ran. (b) When a human preference needs a typesetting capability the class
  lacks, build it (Develop) before the fix round; the author cannot. (c) Small replacement numbers need display math, not
  inline fractions.
- Verified: `make check` + `make qa` green.

### 2026-10-06 (night, 2) — Liczby Wymierne / Definicja liczb wymiernych accepted at rev 1; `nested-sets` component (req-005)
- Plan approval put three choices to the human separately (periodic decimals: leave out; visuals: asked "Nested-sets
  picture"). The registered `venn` cannot show nesting, so I built `nested-sets` (`mgnested{2..4}`, `\mgnestedset`)
  before the write phase: sample, golden, registry entry, `req-005` closed `done`, author skill list updated. First
  render had ring bands too narrow (items touched the outlines); widened to 1.6 cm steps before the author used it.
- Write subagent (rev 1, 4 sections, 4 exercises, both choices recorded as `decision` notes) -> fresh evaluator PASS
  (4 notes) -> human accepted. 0 fix rounds. Register: 7 accepted. No new standing rules.
- Verified: `make check` + `make qa` green.

### 2026-10-06 (late night) — Zbiory / Oś liczbowa accepted at rev 3: temat Zbiory complete
- Flow: plan subagent -> human chose *Adjust* + two separate answers (merge the ordering exercise into theory, number-line
  component as it is; both recorded as `decision` notes by the write subagent) -> write subagent rev 1 -> evaluator FAIL
  (formatting only) -> fix round 1 (rev 2) -> evaluator FAIL (heading stranded) -> fix round 2 (rev 3) -> PASS -> human
  accepted. 2 fix rounds of 3. Register: 6 accepted, all of „Liczby Naturalne i Całkowite” and „Zbiory”.
- Lesson 1: an author subagent reported a fixed stranded heading that was not fixed; the fresh evaluator and a
  `pdftotext` check of the page boundary caught it. Orchestrator verification from files (not messages) earned its keep.
- Lesson 2 (machinery gap, not fixed): `matgraph.cls` does not keep a section heading with its first lines, and the
  `page_breaks` gate does not flag a stranded heading, so authors work around it with a manual `\mg@needspace`
  (used in Działania na Zbiorach and Oś liczbowa). A class-level keep-with-next plus a gate check would fix it for all
  documents; it would change existing layouts, so it needs a deliberate Develop session.
- Also open: the `number-line` tick labels use a hyphen-minus ("-4") while the text uses a true minus (component-level).

### 2026-10-06 (night) — Zbiory / Działania na Przedziałach accepted at rev 1
- Whole flow in one console again: plan subagent -> human approved (and, asked separately this time, chose number-line
  only for visuals) -> write subagent (5 sections, 5 exercises, 2 with a parameter whose `answer_check` re-derives a / x)
  -> fresh evaluator PASS -> human accepted. 0 fix rounds, no new standing rules. Register: 5 accepted.
- Evaluator notes left open (all non-blocking): no exercise with an unbounded interval, ex5 splits across a page,
  one unbalanced-notation fragment in ex5 Krok 3.

### 2026-10-06 (evening) — Zbiory / Działania na Zbiorach: first live plan/write run; `venn` component (req-004)
- First real `/author-loop` first authoring: plan subagent (wrote nothing) -> human approved the defaults ->
  write subagent (rev 1, 5 sections, 4 exercises, no diagrams) -> fresh evaluator PASS. Lesson: the plan listed the
  Venn diagram as optional with default "no" and the orchestrator's approval question repeated that default, so the
  human approved without really deciding. The human then asked for Venn diagrams at review. Orchestrator should put
  such "natural visual is missing" choices to the human as their own question, not as a default.
- Review: human requested Venn diagrams and asked to keep rev 1: archived in `archive/zbiory/dzialania-na-zbiorach/rev1/`
  (tracked, since `build/` is gitignored). Develop in the same console: new `venn` component (`mgvenn{2|3}`,
  `\mgvennshade`, `\mgvennitems`), sample, golden, registry entry, `req-004` closed `done`; author skill list updated.
  Two bugs found while building it: `\clip` takes no options (even-odd rule goes on the scope), and big clip/fill
  rectangles stretch the TikZ bounding box (set explicitly).
- Fix round 1 (author subagent, rev 2) added 5 Venn diagrams; fresh evaluator PASS; the human accepted rev 2 in the
  same console. Register: 4 accepted. No new standing rules.
- Verified: `make check` + `make qa` green.

### 2026-10-06 (later) — One console: `/author-loop` is the standard workflow (F17)
- Why: the human did not want a new session for every role. Independence is of *context*, so fresh
  subagents give it; the only thing that forced fresh sessions was that first authoring ran in the main
  session and tainted it for grading. Now the main console only orchestrates and never writes content.
- Live, in one console: `/evaluate` of NWW/NWD rev 4 -> FAIL (one finding: „jest dzielone” -> „jest podzielne
  przez obie liczby”; human agreed, change request recorded) -> `/author-loop`: author subagent rev 5 ->
  fresh evaluator subagent PASS (digest unchanged, register valid). 1 fix round. The human then accepted rev 5 in the same console (`accepted`, 3 of 3 in the first temat).
- Built: `author_loop.py next` returns `first_authoring` (renamed from `needs_human_authoring`) for a curriculum
  subtemat without an entry; `author-subtemat` gained **subagent plan mode** (writes nothing, returns a plan)
  and **write mode** (approved plan + the human's own words recorded as `decision` notes);
  `author-loop` skill rewritten (plan -> AskUserQuestion approval, verbatim relay -> write -> evaluate -> fix
  rounds -> offers `/evaluate <stem> review`); `evaluate` §0 lets a session that only orchestrated run the
  review. Docs: loop-engineering § One console, authoring-workflow, README, CLAUDE.md, STARTUP. Tests + F17 `passing`.
- Verified: `make check` + `make qa` green (167 engineering + 20 content tests), F00–F17 passing.
- Not yet run live: plan/write modes (first use: the next new subtemat).
- Housekeeping: 9 untracked `input/*.json` topic exports from the human left alone, not committed.

### 2026-10-06 — Author NWW/NWD; first live `/author-loop` run; clean-state hand-out
- Authored „Definicja i sposób liczenia NWW, NWD.” (4 sections, 5 exercises, no diagrams; human chose
  no Euclid and no Compare round first) and, earlier in the session, „Definicja liczb naturalnych…”
  (5 sections, 7 exercises; Option A: 0 is natural), which the human accepted at rev 2 after one fix round.
- First **live `/author-loop`** on NWW/NWD: round 1 (fresh author subagent, then fresh evaluator)
  went rev 2 -> rev 3 and ended `evaluated_pass`; artifact digest unchanged by the checker, register
  valid, report written. It worked as designed. Notes: the stem argument had a stray trailing `.`, which
  the helper rejects (use the stem without it); the author subagent could not quote real exit codes
  (it read PASS lines), so gate results were re-verified from files. The human then asked to drop the
  exponent table (and the earlier comparison table) from §3: done by hand as rev 4, authored, awaiting `/evaluate`.
- Recovered a damaged git object store (4 empty blobs from the 2026-10-05 crash): re-wrote them from the
  working-tree files with matching hashes; `git fsck` clean. No history changed.
- Page-break policy (F15) confirmed on the real Rozkład PDF (2 allowed problem splits); the human likes it as is.
- Lessons: a problem split can strand a lone „Odpowiedź” line on the next page (the gate lets it through as
  info); tightening a few lines upstream fixed it. Sidecar `answer_check`s that test every option
  (weighted sums via Piecewise) are stronger than checking only the right one.
- Verified: `make check` (160 engineering tests) + `make qa` (20 content tests) green; register valid;
  committed (`b93f8af`). `build/` artifacts are gitignored by design.
- **Next:** fresh-session `/evaluate` of NWW/NWD rev 4 + acceptance; then the next subtemat.

### 2026-10-05 — 🔁 Automated fix loop `/author-loop` (F16)
- Why: after each failed `/evaluate` the human had to open a fresh session for the author, then another
  for the evaluator. Independence is about *context*, so fresh **subagents** (stem only) give it
  structurally. New skill `.claude/skills/author-loop/SKILL.md` orchestrates author fix round ->
  evaluation, max **3 fix rounds** (`MAX_FIX_ROUNDS`), ends at `evaluated_pass` or escalates.
- Machine-checked parts: `src/mathpdf/qa/author_loop.py` (`next_step`, `artifact_digest`) +
  `scripts/author_loop.py` (`next`, `digest`). The digest of `.tex` + sidecar is taken before the
  checker and compared after; a change voids the verdict.
- Stays human: first authoring (plan approval) and acceptance (`/evaluate <stem> review`).
  `/author-subtemat` and `/evaluate` got an **Automated mode** section (needs-human stop; evaluator
  skips §8, writes no `human_notes`). Docs: `docs/loop-engineering.md` § Automated fix loop,
  `docs/authoring-workflow.md`, README, CLAUDE.md (now five modes).
- Fixed a stale test: `test_checked_in_register_loads_against_real_series` rejected the `accepted`
  status that the register now legitimately holds.
- Register commit: Rozkład (accepted rev 7), definicja-liczb-naturalnych-calkowitych (accepted rev 2),
  NWW/NWD (rev 1 evaluated FAIL, open change request: power notation without underbrace).
- `make check` + `make qa` green; F00–F16 passing. Not yet run live.
- **Next:** first live run `/author-loop liczby-naturalne-i-calkowite/definicja-i-sposob-liczenia-nww-nwd`;
  watch whether the subagents follow the prompts and whether 3 rounds is the right budget.

### 2026-10-05 — Page-break policy (F15), recovered after a crashed session
- `matgraph.cls` §4.00: no widows/orphans; `definition`/`theorem`/`tip`/`plot` unbreakable; a
  problem up to half a page moves whole, a longer one splits only after ~10 lines; the
  ROZWIĄZANIE header stays with the first solution lines; every split logs `MGBREAK`.
- Tier-2 `page_breaks` check (`qa/pagebreaks.py`) + `docs/pdf-standards.md` § Page breaks +
  rubric dim. 4 + `/evaluate` page-break step. Tests: engineering marker parsing, content probe.
- Recovery: mypy had crashed with an internal error (stale cache; cleared). Diagram goldens
  (number-line, parabola, line-graph) were regenerated, since unbreakable `plot` boxes shift the
  frame ~1px; layout checked visually unchanged. Registry sha256 updated.
- Also committed: the earlier /evaluate result for Rozkład na czynniki pierwsze (rev 7, pass) and
  the new author preference (explain similar-sounding concepts).
- `make check` + `make qa` green; F00–F15 passing.

### 2026-10-05 — ✍️ Author: „Rozkład na czynniki pierwsze” rev 6 (from golden blocks)
- Human decision: not a verbatim copy of the golden blocks; a representative pipeline output that
  uses them as style references. Recorded in the register's `human_notes`.
- Rewritten from scratch in the goldens' structure with fresh numbers: §1 two-trees uniqueness opening
  (60), tree -> ladder bridge (252), 4 exercises (1386; MCQ 450; MCQ 18^3·20; missing exponent 2016);
  §2 student-doubt opening (720), divisor definition + numbers, pairs table (84), choice table -> theorem,
  special cases each with an example, 3 exercises (MCQ divisors of 75; MCQ count 15^2·45; MCQ exactly two
  divisors 223). One exercise per skill across the whole document (primality only in ex7).
- Gates: `qa_report.py` PASS (incl. long_dashes), `verify_answers.py` 7/7 verified. Register: rev 6,
  `authored` (old evaluation removed). Ready for independent `/evaluate` in a fresh session.

### 2026-10-05 — 🏆 `liczba-dzielnikow` rounds 2–5 → second golden block (2 / 8)
- r2 winner C (student-doubt opening, theorem; definitions need real numbers at once; ladders in
  exercise steps), r3 winner D (too many exercises: two checked the same skill), r4 winner A (revision
  of D, 3 exercises; but `p = p^1` with no example), r5 (targeted: only the „Przypadki szczególne” list)
  winner B, **promoted** to `golden_blocks/.../liczba-dzielnikow.tex` (tags theory, method).
- Standing rules added (human's yes): block length matched to subject matter; real-number example right
  after any lettered definition/rule; one exercise per skill. Divisor-pairs example dropped from the
  2026-09-29 rule.
- Bug fixed (mine): I had prepended `variant: vN` to `seed.md`, and `record` took line 1 as the seed,
  so 25 recorded seeds read `variant: vN`. Repaired from the seed files on disk; `new-round` now writes
  the variant line itself and `read_seed()` finds the `seed:` line anywhere (+ test).
- Lessons: targeted revision rounds (keep the winner, change one named thing) converge fast once the
  human's remaining complaint is specific.
- Verified: `make check` + `make qa` green; `compare_blocks.py validate` OK.

### 2026-10-05 — 🏆 Compare round 1 of `liczba-dzielnikow` (none) + divisor-pairs removed
- 5 fresh variants; all gated OK first time. Verdict **none**: „Wszystkie za długie. Wszystkie
  używają diagramu łuków par (divisor-pairs), który jest obrzydliwy: usunąć go z puli.”
- Develop (at the human's request): **removed the `divisor-pairs` component**: sty block, sample +
  golden PNG, registry entry; `req-003` closed `rejected` with a reason; author skill component list
  updated. Historical `golden_blocks/winners/.../jak-rozkladac-r1.tex` still calls it (record only, not
  a golden; would no longer compile).
- Round 2 brief must address: **much shorter**; no divisor-pairs arc diagram (the component is gone).
- Standing rules (human's yes): dropped the divisor-pairs example from rule [2026-09-29]; new rule
  [2026-10-05] block length matched to its subject matter (no padding).
- Verified: `make check` + `make qa` green; `compare_blocks.py validate` OK.

### 2026-10-05 — Develop: `\square` alias + long-dash lint in the house-style gate
- `matgraph.cls`: `\AtBeginDocument{\providecommand{\square}{\mdlgwhtsquare}}`. `\square` was
  undefined under unicode-math and broke Compare rounds; briefs no longer need the warning.
- `qa/style.py`: new `long_dashes` check (`—` or `---` in the document body; preamble and
  comments exempt). It enforces the 2026-10-05 standing rule in `make qa`, `/compare-blocks build`
  and the author/evaluate gates.
- Tests: style unit tests (flags both forms; ignores preamble, comments, en dash) + a gate
  regression (a fragment with `\square` passes; one with `—` fails on `long_dashes`).
- Known consequence: the pre-rule authored doc `build/liczby-naturalne-i-calkowite/rozklad-na-czynniki-pierwsze.tex`
  (rev 5) contains em dashes, so it would fail a re-gate; it will be re-authored from golden blocks.
- Verified: `make check` + `make qa` (19 content tests) green; diagram goldens unchanged.

### 2026-10-05 — 🏆 Compare mode: round 5 of `jak-rozkladac`, first golden block
- New tactic after r4's none: each of the 5 variants **revised the r3 winner** along one assigned
  focus (language, visuals, exercise set, method + pitfalls, critical teacher pass), keeping the
  rest identical so the human could compare against r3. All 5 passed the gates first time.
- Verdict: **none**; the human asked to simply promote the r3 winner. Promoted as the first
  golden block: `golden_blocks/liczby-naturalne-i-calkowite/rozklad-na-czynniki-pierwsze/jak-rozkladac.tex`
  (tags method, worked-example, visual). No new standing rules.
- Lesson: for this block, focused revisions of a strong winner didn't beat it either; two
  consecutive `none` rounds are a good signal to promote.
- Verified: `make check` + `make qa` green; `compare_blocks.py validate` OK.

### 2026-10-05 — 🏆 Compare mode: rounds 1–4 of `jak-rozkladac` (crash recovery)
- Previous session crashed mid-gate in round 2 (5 variants written, compile/gate step cut off;
  round 1 uncommitted). Committed round 1 (winner C; `\mgchapter` long-title wrap in
  `matgraph.cls` + regression test; underbrace rule), then re-ran the build on the existing
  round-2 variants. Mechanical fixes only: `\square` -> `\mdlgwhtsquare` (undefined under
  unicode-math), long inline prime lists split into per-number math so lines wrap.
- Round 2: winner A (visual factor-tree presentation); borrow from D: explain every step.
- Round 3: winner D (intuitive uniqueness opening, tree -> ladder bridge, fitting exercises).
  Saved in `golden_blocks/winners/.../jak-rozkladac-r3.tex`, **not** promoted (human's call).
- Round 4 (r3 winner as reference): **none**; human wants one more attempt to improve r3 next session.
- New standing rules in `state/author-preferences.md`: no long dashes; introduce a method via
  intuitive notation, then bridge explicitly to the notation used in solutions.
- Briefs now carry technical notes (no `\square`, wrappable number lists). Candidate harness
  fixes (Develop mode, not done): define `\square` in the class or lint it in the shape gate;
  lint em dashes in the house-style gate now that it is a standing rule.
- Verified: `make check` + `make qa` green; `compare_blocks.py validate` OK.

### 2026-10-04 — 🏆 Compare mode: block-preference loop → golden blocks (F13, F14)
- **New main goal: quality of each PDF.** Rubric-PASS was not enough for the human, so the loop
  now learns from the human's choices. For one *block* (≈ one `\section`) of a subtemat: 5
  independent variants (parallel subagents, random seeds; Claude Code has no temperature knob),
  machine-gated one by one (shape, lualatex, house style, SymPy answers, tags matching the sidecar
  1:1), shown as one comparison PDF (cover + Wariant A–E, shuffled). The human picks the winner
  and says why (or "none" + a note). Winners promoted by an explicit yes become **golden blocks**
  (target 8).
- Machinery: `src/mathpdf/blocks/` (`variants.py` round/gates/assembly, `record.py` validation),
  `scripts/compare_blocks.py` (status/validate/blocks/new-round/build/record/promote),
  `make golden`. State: `state/block-preferences.json`, `golden_blocks/registry.json` (both
  empty, valid). Skill `.claude/skills/compare-blocks/`; author skill reads golden blocks
  (fallback `good_examples/` until 3 exist); evaluate treats them as intended style. Doc
  `docs/block-preference-loop.md`; CLAUDE.md/README gain the 4th hat.
- Verified: `make all` green (143 engineering + 14 content tests), F13/F14 `passing`; CLI dry
  run end to end in a scratch copy (6-page PDF visually checked).
- **Next:** first real session, `/compare-blocks liczby-naturalne-i-calkowite/rozklad-na-czynniki-pierwsze`.
  Confirm its block list, then round 1 of the first block.

### 2026-10-04 — Fix: Tier-2 registry QA crashed WSL (OOM)
- **Symptom:** the session-start verification crashed the WSL VM (6.7 GiB RAM).
- **Cause:** `run_registry_qa` (concurrent since 2026-10-02) ran 4 lualatex compiles at once; one
  MatGraph compile peaks at **~800 MB RSS** (measured with `/usr/bin/time`, fontspec +
  unicode-math), so ~3.2 GB of compiles on top of pytest, the editor and the agent.
- **Fix:** `registry.qa_workers()` caps the pool at half of `MemAvailable` / 1 GiB per worker
  (max 4, min 1; 2 on this machine); `MATHPDF_QA_WORKERS=<n>` overrides. Tier-1 test
  `tests/engineering/test_qa_workers.py`. `make check` (119 tests) + `make qa` green;
  `make qa` ≈ 30 s with 2 workers.
- Tip: to run Tier 2 without risk to the VM: `systemd-run --user --scope -p MemoryMax=4G make qa`.

### 2026-10-02 — Pending-items audit + doc tidy
- Audit of open items: nothing half-done. Fixed stale text: `requirements.md` §10 (template is
  decided, not open), `STARTUP_CHECKLIST.md` (`generate/` is an intentional empty stub).
- **Fixed `matgraph.cls` `\subsection`** (evaluator finding 6, rev 1): it rendered as light grey sans
  with no marker, because the teal marker was the *label* and subsections are unnumbered (Block 9.2),
  so titlesec dropped it. Marker now rides in the before-title code; heading is Inter SemiBold in the
  primary ink colour. Visually verified on a test page. `make all` green, all goldens byte-match
  (registry samples use no subsections). The reference doc `good_examples/…przedzialach.tex` uses
  subsections, so its render changes **intentionally**; it still compiles clean. Existing authored
  PDFs (rev 5 of Rozkład has no subsections) are unaffected.
- **Human status:** the first subtemat is **not accepted** — the human is still unsatisfied with the
  result; the next step is a further `/evaluate … review` round (their notes → fix round), not
  authoring subtemat 2.
- Other open Develop items: orchestration loop; Tier-2 registry double-compile; sidecar check strength.
- **Side experiment started outside this repo:** `~/projects/matura-grounding/`, a grounding test
  (student subagent cites the PDF on real CKE tasks; a checker lists gaps). Waiting on the human for
  the task set. Details in `state/session-handoff.md`.

### 2026-10-02 — State audit + status refresh
- Audit: `make check` (107 tests) and `make qa` (13 content tests, ~70 s) green; committed the pending
  divisor-pairs work and refreshed stale status text (components 2→4, content progress 0→1 of 20).
- Tier-2 speed-up: `run_registry_qa` now checks components concurrently (4 threads; each compile has its
  own temp dir + distinct PDF name). `qa_diagrams.py` 50 s → 15 s, content tests 70 s → 34 s, full
  `make all` ≈ 66 s; goldens still byte-match. Remaining cost: `make qa` compiles the registry twice
  (script + `test_registry_components_all_pass`) and the golden-mismatch test compiles once more —
  candidates to dedupe if it grows again.

### 2026-09-29 — Fourth component: divisor-pairs (req-003 closed)
- Served `req-003` (filed by the author session for „Rozkład na czynniki pierwsze”, at the human's
  request for a graphic replacing the array of pairs of 100): component id **`divisor-pairs`** —
  `mgdivisorpairs` env + `\mgdpair{small}{large}` (outer→inner) + optional `\mgdaxis{k}`. Nested arcs
  join mirror-image divisors around a dashed axis at √n; a divisor on the axis is the teal dot.
  Plain TikZ, no new packages. Sample `samples/diagrams/divisor_pairs.tex` (n = 100, 25, 12) visually
  verified; golden `divisor_pairs.png` + sha256 in the registry (`seeded`). Author skill component
  list updated; queue 0 open. (The factor-tree component from req-002 stays removed.)
- **Next (done since):** the author session re-ran it as revision 5 (evaluated PASS, no open change
  requests); only the human's acceptance is outstanding.

### 2026-09-28 — Human-in-the-loop record: notes, acceptance, standing rules (F12)
- **Gap closed:** the human's opinions after an evaluation used to live only in chat (the human was
  a courier between author and evaluator). Now the *agents* record them — no notes file is ever
  hand-edited.
- **Register:** `human_notes` `{date, source, kind: decision|change_request|feedback, revision,
  note}`; new status **`accepted`** (+ `acceptance` block) reachable only by explicit human sign-off
  after a PASS, refused with open change requests (a change request is *open* until a fix round bumps
  `revision`). `make progress` gains `[?]` awaiting acceptance, `[c]` changes requested, `[x]` accepted.
- **`state/author-preferences.md`:** standing rules the human promotes; bullet format validated
  (`src/mathpdf/qa/preferences.py`), read by every author session and by the evaluator.
- **`/evaluate` §8 human review** — the recurring step: asks decision + own opinions, records notes,
  offers to promote general opinions to rules, logs to the report; re-runnable alone with
  `/evaluate <stem> review`. Correctness findings can never be waived. Author skill now loads the
  rules + open change requests itself on a fix round (no pasting) and records steering decisions.
- Docs: authoring-workflow § "Human review", README phases 2–3. `make all` green (107 engineering + 13
  content tests).
- **Try it now:** the first real run left `liczby-naturalne-i-calkowite/rozklad-na-czynniki-pierwsze`
  `evaluated_fail` (from the user's other sessions; committed as found) — run
  `/evaluate liczby-naturalne-i-calkowite/rozklad-na-czynniki-pierwsze review` in a fresh session to
  exercise the new step, then a fix round.

### 2026-09-28 — factor-tree component built, then removed
- Built `factor-tree` for `req-002` (commit 9543cbd), then **removed at the user's request** (did not
  like it): sty block, sample, golden and registry entry are gone; registry is back to 3 components.
  `req-002` closed `rejected` with a reason (history kept in the queue). The author is unblocked
  only by a new request with a different design, or by writing „Rozkład na czynniki pierwsze”
  without a tree diagram.

### 2026-09-28 — Database topic export read natively; dział level dropped (F11)
- New `input/liczby_naturalne_i_calkowite.json` is the curriculum DB's own export (one *topic*:
  `name`, `subtopics[]`, `task_groups[]`, multiple-choice exercises) and broke `make check` /
  `make progress` (every `input/*.json` is indexed as a series). **User decision:** the DB is the
  source of truth and its scope is correct; hierarchy is **temat → subtemat**, paths become
  `build/<temat>/<subtemat>` (no dział).
- `src/mathpdf/input/export.py` converts the export to the series shape before validation
  (sort_order, whitespace-collapsed names, `importance`→`waznosc`, MCQ → content + correct answer);
  `dzial` is now an optional ignored label. `naming.stem_for(temat, subtemat)`; register drops
  `dzial` (it was empty, no migration). Docs + both skills updated. `make progress`: 20 subtematy.
- **Slug length rule:** each path segment ≤ 50 chars (`naming.MAX_SLUG_LEN`), cut at the last whole
  word; concept-list names shorten (e.g. `definicja-liczb-naturalnych-calkowitych`). The Polish
  name stays intact inside the document. A test guards against slug collisions within a temat
  across all input files (currently none). Longest stem now 77 chars.

### 2026-09-03 — Subtemat progress register: what is done, and at what stage (F10)
- **`state/subtemat-register.json`** — the system-of-record for *content* progress, the counterpart
  to `feature_list.json` (harness progress). Lifecycle: absent (**not started**) → `authored`
  (triple written, machine gates green, awaiting the checker) → `evaluated_pass` /
  `evaluated_fail`; a failed document returns to `authored` with `revision + 1`.
  **Not-started is derived**, never pre-populated — the file records only work that happened, so
  it cannot overstate progress, and coverage is computed by diffing against `input/*.json`.
- **Machinery:** `src/mathpdf/qa/subtemat_register.py` (typed load + path-tagged validation +
  curriculum cross-check + coverage join) and `scripts/subtemat_register.py` / **`make progress`**
  (grouped report, `--todo`, `--series`, and a "next up" line prioritising fail → authored → not
  started). 23 engineering tests → **F10** `passing`.
- **`src/mathpdf/naming.py`** — the output-naming slug rule (`docs/authoring-workflow.md`
  § "Output naming") made **executable** for the first time; the register *derives* each entry's
  `stem` and rejects a path that violates the contract. Reproduces the documented example exactly.
- **Validation enforces the contracts, not just the shape:** the `(temat, subtemat)` pair must
  exist in the named series; an evaluated entry's `verdict` must agree with its `status`; and
  `evaluation.by` must differ from `authored.by` — **CLAUDE.md constraint 5 (the maker never
  grades its own content) is now machine-checked in the record itself**.
- **Both role skills write it:** author skill §7 files the `authored` entry after its gates go
  green (and may not write an `evaluation` block); evaluate skill §7 files the verdict + report
  path. The author's write-scope wording updated: the queue **and** the register are now the two
  state files an author session may touch outside `build/`.
- Docs: `docs/authoring-workflow.md` gains the register contract; architecture records it as a
  key decision, fills in the "evidence/state format TBD" gap, and downgrades *orchestration* to
  "per-subtemat status done, the driving loop remains"; README gains a "Tracking what is done"
  section; CLAUDE.md/STARTUP get `make progress`.
- `make all` green (81 engineering + 13 content tests). Register currently empty — 17 subtematy
  across 2 series all report *not started*, which is the honest state.

### 2026-07-12 — Harness audit: verified working; drift fixed, gates strengthened
- **Audit verdict: the harness works.** Evidence: all **10 feature verification commands re-run
  literally and pass** (`scripts/verify.py` engineering + content tiers); `make all` green;
  every test carries a tier marker (0 unmarked of 71); registry↔`matgraph-diagrams.sty` fully
  consistent (all envs/commands/references/goldens exist); goldens byte-stable; queue/requests,
  sidecar fixture, skills integrity all green; `verify.py` runs commands with the venv on PATH
  from repo root (sound).
- **Drift found & fixed:** CLAUDE.md topic-docs still called requirements/DoD/architecture
  "placeholders" (contradicting its own constraint #1); architecture.md still said the SymPy
  verifier was "planned next", the LuaLaTeX QA path "to settle", QA modules "to add"; STARTUP +
  PROGRESS said features F00–F08 (F09 existed). All corrected; architecture "to settle" now
  lists only the genuinely open items (matgraph.cls fixes, orchestration).
- **Gates strengthened where claims overclaimed reality:**
  - **F02** said "types clean for src/scripts/tests" but mypy config only covered `src` → mypy
    `files = ["src", "scripts", "tests"]` (30 files, `--strict`, clean).
  - **F00** never required `lualatex` (the pipeline engine!) → added to behavior + command;
    `init.sh` now fails without lualatex and warns without `pdftoppm` (silent golden-skip risk).
  - **init.sh Tier-2 step was weaker than `make qa`** (missing diagram-registry QA + answer
    verification) → now runs the full gate; **re-ran `./init.sh` end-to-end: green**.
- **Residual notes (accepted):** session-handoff.md refreshed with a current entry (was 5
  features stale — checklist only mandates it mid-task, but a fresh block was cheap);
  `verify.py --tier content` isn't wired into `make qa` (its commands are equivalent to the qa
  lines — acceptable duplication, noted for later).

### 2026-07-12 — Third component: line-graph (req-001 closed)
- First request served **through the demand queue**: took `req-001` (linear-function graph,
  filed for the Funkcja liniowa series) → seeded component id **`line-graph`** → closed the
  request `done` with a resolution note. Queue now 0 open.
- Added to `matgraph-diagrams.sty`: `mglinegraph{xmin}{xmax}{ymin}{ymax}` env (mg/axis,
  per-component `grid=none`, same discipline as mgparabola) + `\mgline{a}{b}[series]`
  (y = ax + b; series 1..3 → mg/plot1 solid teal / mg/plot2 charcoal dashed / mg/plot3 slate
  dotted — supports parallel/perpendicular two-line plots) + `\mglinepoint{x}{y}` (lattice
  point); **shares `\mgroot`/`\mgyintercept` marks with the parabola component**.
- Reference sample `samples/diagrams/line_graph.tex` — three cases: rising 2x−6 (req-001's own
  example; zero + y-intercept marked), falling −x/2+2 (+ lattice point), and parallel pair
  y=3x+4 / y=3x−1 (series 2 shows the dashed secondary style — **by template design**, Block 3/5).
  **Visually verified** clean/overlap-free; golden `line_graph.png` (150 dpi, SOURCE_DATE_EPOCH
  pinned) + sha256 in the registry, status `seeded`.
- `scripts/qa_diagrams.py` validates all **three** components; number-line + parabola goldens
  unchanged (no regression from the .sty append). Author skill §4 component list updated.
- **Decision (recorded in the request resolution):** `mg/axis` promotion of minimalist defaults
  deferred again — the shared style is used by hand-written blocks in the reference document,
  which is under a byte-identical render guarantee; `grid=none` stays per-component.

### 2026-07-12 — Diagram demand queue: author→developer channel (F09)
- **`state/diagram-requests.json`** — the persistent demand queue the architecture promised
  ("harvest backlog", docs/diagram-library.md piece 4) but never realized; reconciled with the
  human-supervised authoring model (author never emits freeform TikZ — demand arrives as an
  explicit stop + a filed request). Author appends `open` requests (unique `req-NNN` id, date,
  requested_by, title, needs, example, optional suggested_params); Develop closes them `done`
  (must point at a real registry component id) or `rejected` (reason). The only pipeline file an
  author session may write outside `build/`.
- **Machinery:** `src/mathpdf/qa/diagram_requests.py` (typed load + path-tagged validation +
  registry cross-check) and `scripts/diagram_requests.py` (validates + lists, open first —
  Develop work items). 13 engineering tests → **F09** `passing`; skills/docs updated
  (author skill §4 files-then-stops; diagram-library piece 4 + sequence (d); README Phase 1
  step 5 + repo map; STARTUP_CHECKLIST surfaces the queue for Develop sessions).
- **Seeded with real demand:** `req-001` — linear-function graph component (needed by the
  Funkcja liniowa series' „Wykres funkcji liniowej"), minimalist style per mgparabola, with
  suggested signature; ties into the pending "promote minimalist defaults into mg/axis once a
  second plot-type exists" decision.
- `make all` green.

### 2026-07-12 — Test input series: Funkcja liniowa
- Added `input/funkcja_liniowa_series.json` (user request, for the first real `/author-subtemat`
  run): dział **Funkcja liniowa**, 2 tematy, 6 subtematy, sample zadania with calibration
  answers (all math double-checked). Passes `scripts/validate_input.py`.
- Heads-up recorded: graph-centric subtematy (e.g. „Wykres funkcji liniowej") will hit the
  **missing line-graph diagram component** (registry has only number-line + parabola) — the
  author will stop at that gap per its skill; either author a non-graph subtemat first (e.g.
  „Miejsce zerowe funkcji liniowej") or seed a line component in a Develop session.
- Author skill §0: input wording generalized to multiple series files in `input/`.

### 2026-07-12 — README: human manual for the content agents
- Replaced the thin "authoring end to end" list with a full operator manual: Phase 1 Author
  (worked example `Notacja wykładnicza`, real slug paths, plan-review steering point, the exact
  gate commands the agent runs, stop-don't-improvise on missing diagram components), Phase 2
  Evaluate (fresh-session requirement + refusal guard, what gets re-derived, where the report
  lands), Phase 3 fix loop (+ note that `build/` is gitignored — archive accepted artifacts),
  a what-lands-where cheat sheet, and don'ts. Also fixed the stale "runs `make qa`" claim.
- Docs only; `make all` green.

### 2026-07-12 — Role-skill clarity pass: naming, id linkage, artifact-gate commands
- Audit of both role skills from the roleplaying agent's perspective closed four gaps:
  - **Output naming rule defined** (was unspecified): path segments are **ASCII slugs** of the
    input names (lowercase, Polish diacritics transliterated, non-alphanumerics → `-`) —
    contract in `docs/authoring-workflow.md` § "Output naming", referenced from the author
    skill + requirements §7. Example: „Potęgi i pierwiastki” → `potegi-i-pierwiastki`.
  - **Exercise id linkage formalized** (was a vague "referenced from the .tex comment"):
    `% answers: exN` directly above each `\begin{problem}`, ids 1:1 with the sidecar's
    `exercises[].id`, no orphans; the evaluator's coverage cross-check now names the convention.
  - **Author's §6 self-check fixed** (was wrong: told the author to run `make qa`, which only
    checks `samples/`, never `build/`): now the exact per-artifact commands —
    `scripts/qa_report.py <stem>.tex` + `scripts/verify_answers.py <stem>.answers.json`.
  - **PDF placement bug fixed** (`qa/compile.py`): compiled PDFs used to land flat in `build/`
    (name collisions across tematy; broke the sibling-triple contract). New `pdf_destination()`:
    sources under `build/` keep the PDF as a **sibling**; samples stay flat. Verified end-to-end
    (MatGraph doc at `build/a/b/c.tex` → sibling `c.pdf`); +2 engineering tests.
  - Also: author skill gained §0 "Resolve the input" (argument = subtemat name resolved against
    `input/*.json`; ambiguity/missing → list candidates and ask, never guess).
- `make all` green (45 engineering + 13 content tests).

### 2026-07-12 — /evaluate skill: the independent checker (F08)
- **`.claude/skills/evaluate/SKILL.md`** — the evaluator role from `docs/authoring-workflow.md`,
  completing the maker/checker pair. Procedure: **independence guard** (refuses to grade a
  document authored/edited in the same session; sees only the artifact + repo contracts, never
  the authoring transcript) → locate the `<stem>.{tex,pdf,answers.json}` triple → **re-run the
  machine gates** as evidence (`qa_report.py`, `verify_answers.py`; red gate = overall fail) →
  **coverage cross-check** (.tex problems ↔ sidecar ids both ways; `unverifiable` reasons genuine)
  → **independent re-derivation** of every worked step (beyond the sidecar's final-result checks)
  + capability-bar check on the theory → **visual page review** (pdftoppm → read the PNGs) →
  grade all rubric dimensions → write **`<stem>.evaluation.md`** (rubric block + located findings
  + machine-gate evidence + reviewer attestation). Grades only; never edits artifact/machinery.
- **Rubric aligned with DoD §B.7:** added dimension 5 **Language (Polish)** to
  `state/evaluator-rubric.md` (+ output-format line, report-file convention). Overall pass =
  gates green + coverage complete + all five dimensions ≥ pass.
- **F08** (engineering) added → `passing`: `tests/engineering/test_skills.py` (7 tests) keeps
  both role skills from rotting — frontmatter valid (name matches dir, real description),
  every repo path referenced by a skill exists, independence/rubric/report guards present.
- Docs de-futured `/evaluate`: authoring-workflow, DoD §B.7, requirements §5/§6, README (3rd hat
  🔎 + end-to-end step 5), CLAUDE.md mode selection (Evaluate mode between Author and Develop).
- **Next:** author the first real subtemat with `/author-subtemat`; then `/evaluate` it fresh.

### 2026-07-12 — SymPy answer-verifier built (F07)
- **`src/mathpdf/qa/verify_answers.py`** — two layers mirroring the input gate: (1) sidecar
  **schema validation** (path-tagged problems, `AnswersValidationError`; track enum, per-kind
  required fields, `tol >= 0`, duplicate-id check) into a typed model; (2) **re-derivation** of
  every `answer_check` per the docs/authoring-workflow.md contract: `sympy_equiv`
  (simplify-diff + `.equals` fallback), `numeric` (|N(expr) − value| ≤ tol, default 0),
  `set_equiv` (set equality incl. canonicalization), `equation_solutions` (`solveset` over
  reals by default, optional `domain: complex`; accepts `Eq(...)`, relationals/inequalities,
  `lhs = rhs`, or expr ⇒ = 0), `unverifiable` (**WARN**, surfaced, never counted as verified,
  does not fail the gate). Verifier never crashes: parse/derivation errors become `failed`
  results. `{2, 3}` accepted as `FiniteSet` shorthand.
- **Runner** `scripts/verify_answers.py` (files or dirs, recursive `*.answers.json`; exit 1 on
  any schema problem or failed check) wired into **`make qa`** over `samples/answers/`.
- **Canonical fixture** `samples/answers/sample.answers.json` — one exercise per kind (incl. a
  `solveset`-based `set_equiv` re-derivation and one `unverifiable`); verifies 4/0/1.
- **Deps/config:** `sympy>=1.12` (1.14.0 installed) as the first runtime dependency; mypy
  override for untyped `sympy.*`.
- **F07** (content) added → `passing`. Evidence: 22 engineering tests (schema accept/reject,
  per-kind true-pass/wrong-fail, no-crash, runner exit codes) + 2 content tests (fixture green,
  WARN surfaced); ruff + `mypy --strict` clean; `make all` green.
- **Next:** the `/evaluate` skill (independent checker vs `state/evaluator-rubric.md`), then
  author the first real subtemat with `/author-subtemat`.

### 2026-07-11 — Human-facing README + session mode selection
- Rewrote `README.md` as a human guide centred on **two modes**: 🛠️ Develop (engineer the
  pipeline) vs ✍️ Author (create content via `/author-subtemat`) — when to use each, what to say
  at session start, one-hat-per-session, and how the two never get confused (default = Develop;
  author mode won't touch machinery and stops at gaps like a missing diagram component).
- Added a **mode-selection step** to `CLAUDE.md` "Start here" so the agent takes the author hat on
  `/author-subtemat` (or authoring intent) and does not default into engineering; asks if ambiguous.
  Also de-staled constraint #1 (requirements/DoD are set, not placeholders).
- Docs only; `make check` + `make qa` green.

### 2026-07-11 — Major pivot: generation = human-supervised Claude Code (no LLM API)
- **Decision (user):** do NOT connect an external LLM API. The generate stage becomes a
  **human-supervised Claude Code session** driven by a "role-play" skill. Trades autonomous scale
  for human editorial control + the repo's existing verification backstop. Fits the harness ethos.
- Dropped: `anthropic` SDK, API keys, model tiers (haiku/sonnet), Batches, prompt-caching-as-API,
  per-token cost model (requirements §5 rewritten; the `claude-api` skill work is now moot for the
  pipeline). Nothing to uninstall — the SDK was never wired.
- **Output = hybrid:** author writes the MatGraph `.tex` directly (human-editable deliverable) +
  a machine-checkable **answers sidecar** (`<subtemat>.answers.json`) that feeds a SymPy verifier.
- **Built this session:** `/author-subtemat` skill (`.claude/skills/author-subtemat/SKILL.md`) —
  the author (maker) role; `docs/authoring-workflow.md` — workflow + answer-sidecar contract
  (`answer_check` kinds: sympy_equiv / numeric / set_equiv / equation_solutions / unverifiable).
  Maker/checker preserved: a future `/evaluate` skill grades independently (sees only the artifact).
- Kept + now more central: the QA gates (compile/structural/style/golden), the diagram registry,
  the DoD — the backstop this workflow relies on. Reconciled requirements §5/§6, architecture, DoD,
  CLAUDE.md.
- **Next:** build the SymPy answer-verifier (`qa/verify_answers.py` + `sympy` dep + a runner +
  tests) that re-derives each sidecar `answer_check`; then optionally the `/evaluate` skill. Then
  the human can author a first real subtemat with `/author-subtemat`.

### 2026-07-11 — Second component: parabola (vertex / roots)
- Added `mgparabola` (pgfplots) component to `matgraph-diagrams.sty`: centred axis (mg/axis) +
  `\mgparabolacurve` (mg/plot1) + `\mgvertex`/`\mgroot`/`\mgyintercept` (mg/point, each with
  optional `[label][placement]`) + `\mgsymmetry` (dashed axis of symmetry, mg/geodash). Marks the
  key points a matura quadratic problem needs.
- Reference sample `samples/diagrams/parabola.tex` — three cases: two-root downward
  ($-x^2+2x+3$), two-root upward ($x^2-4$), and no-real-roots vertex-only ($(x-1)^2+1$).
- **Minimalist house style adopted for graphs** (user direction): draw the curve + a teal dot at
  each key point (roots, vertex); the numbers live in the caption + axis ticks — no grid, no
  in-plot text labels, no auxiliary lines. This drives label-overlap risk to ~zero instead of
  fighting placement per diagram. The `mgparabola` axis sets `grid=none`; marks are called bare
  (`\mgroot{-1}`, `\mgvertex{1}{4}`); labels / `\mgsymmetry` / `\mgyintercept` remain opt-in
  escape hatches. **Visually verified** clean/overlap-free. Golden `parabola.png` regenerated;
  sha256 updated in the registry.
- Decision (user): keep `grid=none` **per-component** for now (only in `mgparabola`); revisit
  promoting minimalist defaults into the shared `mg/axis` once a second plot-type component
  exists and the pattern is clear.
- Registered as component id `parabola` (status `seeded`). `scripts/qa_diagrams.py` now validates
  **both** components; number-line golden still matches (no regression). `make all` green.
- Viewing samples: golden PNGs live in `samples/diagrams/*.png`; `make qa` also emits
  `build/{number_line,parabola}.pdf`.
- **Next:** continue step (d) — right triangle / coordinate-plane components, same discipline;
  begin harvesting from the (future) escape-hatch backlog.

### 2026-07-11 — Tier-2 lualatex QA path built (F06)
- **Engine auto-selection:** `qa/compile.py` generalized (engine + `TEXINPUTS` +
  `SOURCE_DATE_EPOCH`); `qa/report.run_content_qa` now detects `\documentclass{matgraph}` and
  compiles those with **lualatex** against the shipped assets (deterministic), pdflatex otherwise.
  sample.tex (article) unchanged → **F03 preserved**.
- **House-style compliance** (`qa/style.py`): lints hand-written `tikzpicture`/`axis` blocks for
  raw `xcolor` names / hex / colour models / in-body `\definecolor`; MatGraph docs only. Docs
  that call registered components have no raw blocks → pass trivially.
- **Golden-render guard** (`qa/golden.py`): rasterizes page 1 at 150 dpi, byte-compares to the
  registry golden; graceful skip if `pdftoppm` absent.
- **Registry-driven runner** (`qa/registry.py` + `scripts/qa_diagrams.py`): validates every
  component in `state/diagram-registry.json` (compile+structure+style+golden). Wired into
  `make qa`.
- **Feature F06** (content) added → `passing`. Evidence: number-line green end-to-end; 11
  `tests/content` pass incl. raw-colour/hex/definecolor negatives + a golden-mismatch guard;
  ruff + `mypy --strict` clean; `make all` green.
- **Next:** step (d) — grow the core library on demand (coordinate plane, parabola with
  vertex/roots, right triangle), each entering via the same registry + golden discipline;
  harvest recurring freeform shapes from the escape-hatch backlog.

### 2026-07-11 — Diagram registry + first component (number-line) seeded
- Built the first real high-level component in `matgraph-diagrams.sty`: environment
  `mgnumberline{xmin}{xmax}{tick-from}{tick-to}` + `\mgintervalA/B/C→R{x1}{end1}{x2}{end2}{label}`
  (end ∈ closed|open; two-piece results = two `\mgintervalR` calls). Draws set-operation
  interval diagrams so pipeline .tex never hand-writes the axis/ticks/endpoints. Consumes only
  Block-3 tokens + Block-6b styles.
- Created **`state/diagram-registry.json`** — the generator↔QA contract: per component id,
  signature, param rules, `used_by`, reference sample, golden render + sha256, style deps, QA
  checks. Seeded with `number-line` (status `seeded`).
- Reference sample `samples/diagrams/number_line.tex` (union + two-piece difference) compiles
  under LuaLaTeX; **visually verified** (filled/hollow endpoints, track stacking, colours,
  labels all correct). Golden `samples/diagrams/number_line.png` (150 dpi, SOURCE_DATE_EPOCH
  pinned) saved; sha256 recorded in the registry.
- Regression-safe: the split reference doc `…przedzialach.tex` **still renders byte-identical**
  to baseline (all 4 pages) after adding the component. `make check` + `make qa` green.
- **Next:** step (c) — the Tier-2 **lualatex QA path** that (1) compiles generated docs, (2)
  checks style compliance (only `mg/*` styles / tokens), (3) enforces the golden render as an
  automated guard; then grow the library (coordinate plane, parabola, right triangle) on demand,
  harvesting from the escape-hatch backlog.

### 2026-07-11 — Split matgraph.cls → cls + diagrams.sty (behind unchanged render)
- Moved the diagram/component layer (Blocks 5 function plots / 6 geometry / 6b number line)
  **verbatim** out of `matgraph.cls` into new `src/mathpdf/render/assets/matgraph-diagrams.sty`;
  the class now loads it via `\RequirePackage{matgraph-diagrams}` at the same point (after the
  Block 10 graphics packages + Block 3 colour tokens). `.cls` 824 → 712 lines.
- **Verified behavior-preserving:** compiled the reference `good_examples/…przedzialach.tex`
  (which exercises the diagram styles) with LuaLaTeX before and after, `SOURCE_DATE_EPOCH`
  pinned, rasterized at 150 dpi → **all 4 pages byte-identical** (same SHA-256). Harness green:
  `make check` + `make qa` pass.
- This is step (a) of the `docs/diagram-library.md` build sequence. Identity `.cls` is now the
  stable contract; the library grows in the `.sty`.
- **Next:** step (b) — define `state/diagram-registry.json` + seed the number-line as the first
  registered component; then (c) the lualatex Tier-2 QA path (incl. a golden-render regression
  guard so "unchanged render" stays enforced automatically).

### 2026-07-11 — Diagram-library growth plan approved
- Flagged that `matgraph.cls` is **not final**: identity layer (fonts/colors/boxes) stable, but
  the **component layer** (Blocks 5/6/6b) is only styles+vocabulary — no parameterized shapes yet
  and it will grow continuously.
- **Decisions (user-confirmed):** (1) growth strategy = **seed core archetypes on demand +
  constrained freeform escape hatch (named `mg/*` styles only, tagged) + harvest recurring shapes
  into the library**; (2) **split the class**: keep `matgraph.cls` as the stable identity
  contract, move the diagram layer into a growing `matgraph-diagrams.sty`.
- Governance: a `state/diagram-registry.json` becomes the generator↔QA pivot (generator prompt
  built from it; Tier-2 QA validates against it); every component enters with a compile test +
  golden render; QA depth staged (v1 = compiles + style-compliant + structural; geometric
  correctness later).
- Wrote `docs/diagram-library.md`; referenced from architecture, requirements §3, CLAUDE.md.
- **Next (when building):** split `.cls`→`.sty` behind an unchanged render; define
  `diagram-registry.json` + seed the number-line component; build lualatex Tier-2 QA path.

### 2026-07-11 — Template decided: adopt MatGraph
- User provided **`matgraph.cls`** (their MatGraph LuaLaTeX class) as the house style; adopted
  it, superseding the earlier A/B mock-ups (deleted). Canonical copy:
  `src/mathpdf/render/assets/matgraph.cls`. Reference doc:
  `good_examples/zbiory_dzialania-na-przedzialach.tex`.
- Verified end-to-end: compiles with **LuaLaTeX** (all fonts present — Pagella, Pagella Math,
  Cursor, Inter, Inter Display); boxes + number-line diagrams render correctly.
- **Engine change:** pipeline output is LuaLaTeX, not pdflatex. Generator must emit MatGraph
  environments (`\mgchapter`, definition/theorem/tip/problem/solution/plot); **diagrams
  (number-line/geometry) now in scope**. Tier 2 QA compile must gain a lualatex path.
- Updated requirements §3, architecture, DoD; saved template memory. Harness still green.
- User note: class is "mostly right" — fix imperfect bits as we hit them.
- **Next:** design the generator↔QA contract (how invented exercises are emitted +
  machine-verified), then build the generate stage / lualatex QA path.

### 2026-07-11 — Feature F05: input validation (Tier 1)
- Built `src/mathpdf/input/` — typed model (`Series`/`Temat`/`Subtemat`/`Zadanie`) +
  `validate_series` (schema) + `load_series` (syntax+schema, raises `SeriesValidationError`
  with path-tagged messages). `kolor`/`waznosc` carried but ignored.
- Runner `scripts/validate_input.py` (exit 1 on invalid → gates the pipeline). Tests
  `tests/engineering/test_input_validation.py` (10, accept-valid + reject-malformed + bad JSON).
- F05 added to `feature_list.json` (engineering, passing). `make check` + `make qa` green.
- **Next:** design the LaTeX template + generator↔QA contract together (see requirements §10),
  then the generate stage.

### 2026-07-11 — Requirements gathering (v1.2: round-2 answers)
- Output = **both `.tex` and `.pdf`** per subtemat at `build/<dział>/<temat>/<subtemat>.*`.
- Theory length = **capability bar**: a student can solve similar matura exercises unaided.
- Generation receives the **enclosing `temat`** (sibling subtematy) for scope awareness.
- LaTeX template = **to design together** (dedicated step). Batch = one series file/run (assume).
- **Requirements v1 complete.** Next: (a) design the LaTeX template + generator↔QA contract
  together, or (b) build Tier-1 **input validation** (schema + JSON) as the first feature.

### 2026-07-11 — Requirements gathering (v1.1: decisions closed)
- Closed open questions: **podstawowa only** for v1 (rozszerzona later); exercises-per-category
  **∝ matura type variety**; `kolor`/`waznosc` **ignored**; **coherent shared house-style
  template** required (no branding); verification = **final result + AI review** (no
  intermediate-step symbolic check in v1).
- **Models (dev budget):** generator `claude-haiku-4-5` ($1/$5), checker `claude-sonnet-4-6`
  ($3/$15); upgrade path Sonnet/`claude-opus-4-8` ($5/$25). Cost levers: Batches API + prompt
  caching. (Confirmed against `claude-api` skill.)
- **Fixed** `input/sample_series.json` (was invalid JSON) → now valid, 11 subtematy.
- Updated `docs/requirements.md`, `definition-of-done.md`, `architecture.md` accordingly.
- **Next:** confirm remaining questions (§10: PDF naming, theory length, template specifics,
  batch input), then design architecture and start Tier-1 input validation + generate stage.

### 2026-07-11 — Requirements gathering (v1)
- Interviewed the user; wrote `docs/requirements.md` v1 and `docs/definition-of-done.md` v1,
  sketched `docs/architecture.md`.
- Domain: Polish **matura** math materials; tracks **podstawowa** / **rozszerzona**; Polish
  language; content generated by Claude.
- Granularity: **one PDF per subtemat**. Input model: dział → tematy → subtematy → `zadania`
  (skill-category → sample exercises). Reference: `input/sample_series.json`.
- **Pivotal decision:** input `zadania` are **scope hints**, not problems to solve — the system
  **invents** its own matura-style example exercises and works them step-by-step. So correctness
  must be earned via symbolic/numeric verification + independent AI checker (input answers are
  reference only).
- Per subtemat the AI produces: **theory/explanation** + **worked solutions** (to invented
  exercises). Track "selects content".
- Found `input/sample_series.json` is **invalid JSON** (missing value near line 243) → input
  validation must be an explicit Tier 1 stage; offered to fix the sample.
- **Next:** close open questions in `docs/requirements.md` §10, then design architecture and
  begin Tier-1 input validation + the generate stage.

### 2026-07-11 — Initialization phase
- Set up the harness per *Learn Harness Engineering* (walkinglabs): five subsystems +
  feature list + clean-state + init phase separated from feature work.
- Chose stack Python + LaTeX; manual-driven loop (loop documented, not autonomous).
- Implemented a working Tier 2 content-QA module (`src/mathpdf/qa/`): compilation + structural
  checks. Seeded canonical `samples/sample.tex`.
- Established two-tier testing: engineering (`tests/engineering`, `make check`) vs content QA
  (`tests/content`, `make qa`).
- Ran init phase end-to-end; committed first clean checkpoint.
- **Next:** requirements gathering.

## Compare: zbiory/dzialania-na-przedzialach zapis-i-os, rounds 2-3 (2026-10-08)
- Round 2: winner A (question opening "od 3 do 8"). Round 3: winner A (first interval closed both ends, kinds of ends introduced later), promoted to golden (theory, method, visual).
- Golden blocks: 3 / 8. No standing rules added (candidate offered: introduce the simplest interval form first).

## /author-loop: zbiory/dzialania-na-przedzialach accepted (2026-10-08)
- Rev 5: section 1 replaced by golden block zapis-i-os (r3); rev 6: `\nopagebreak` fix for a stranded lead-in; rev 7: `\newpage` before "Suma przedziałów" (workaround for a stranded heading the class did not keep with its text). Rev 7 evaluated PASS and accepted by the human. 12 / 46 subtematy accepted.
- Open: root-cause the stranded heading in matgraph.cls; record the whole document as a golden example.

## Define-wartosci-bezwzglednej rewrite + QA/class changes (2026-10-08)
- `wartosc-bezwzgledna-wprowadznie/definicja-wartosci-bezwzglednej` rewritten via /author-loop (old rev 2 archived in build/archive/), rev 6 accepted.
- `matgraph.cls`: `\mg@headspace` 100pt -> 220pt (a heading keeps room for a lead-in and the first box); `qa.pagebreaks.stranded_leadins` fails a page ending with a colon lead-in (reads the PDF). Re-render of the 12 accepted documents is in build/rerender/ (not committed); not yet reviewed by the human.
- New standing rules: "Na liczbach" numbers on separate lines; theorem first, example before it only when it appears naturally earlier.
- Open: `golden_documents/` snapshot of the przedzialy document predates the headspace change; the other wartosc-bezwzgledna subtemat is still to be redone.

## Szacowanie wartosci i opuszczanie znaku rewritten (2026-10-08)
- Archived rev 6 to build/archive/; new document written from scratch via /author-loop, rev 3 accepted. Both wartosc-bezwzgledna subtematy are now rewritten and accepted (12 / 46).

## Potegi o wykladniku calkowitym: subtemat 1 accepted (2026-10-08)
- Golden blocks from the temat: co-oznacza-potega (r1, C) and mnozenie-dzielenie-potegi (r1, A); golden 5 / 8.
- `potegi-o-wykladniku-calkowitym/definicja-potegi-o-wykladniku-naturalnym` authored via /author-loop, rev 4 accepted (13 / 46). Remaining in the temat: wzory-na-potegach, notacja-wykladnicza, lokaty.
- `potegi-o-wykladniku-calkowitym/wzory-na-potegach-mnozenie-dzielenie-potegowanie` authored via /author-loop, rev 1 accepted on first evaluation (14 / 46). Remaining in the temat: notacja-wykladnicza, lokaty.
- `potegi-o-wykladniku-calkowitym/notacja-wykladnicza` authored via /author-loop, rev 1 accepted on first evaluation (15 / 46). Remaining in the temat: lokaty.
- `potegi-o-wykladniku-calkowitym/lokaty` authored via /author-loop, rev 2 accepted (16 / 46). The temat "Potegi o wykladniku calkowitym" is complete (4 / 4). Open note from the evaluation: a rounding chain in section 4 ("1000*1,1001 = 1100,13") is inconsistent although the result is right.

## Legacy input series removed (2026-10-08)
- Human decision: `input/sample_series.json` and `input/funkcja_liniowa_series.json` were legacy and are deleted. `sample_series.json` was the only source of the temat "Potęgi o wykładniku całkowitym", so it was extracted to `input/potegi_o_wykladniku_calkowitym.json` and the 4 accepted register entries were repointed to it. The 7 duplicate subtematy (Pierwiastki, Potęgi o wykładniku nie-całkowitym) are gone from the register's coverage.
- Register coverage is now 33 subtematy: 16 accepted, 17 not started. The funkcja liniowa tematy no longer exist as input (no export in `input/`); `docs/` examples, tests, `scripts/validate_input.py` and the author skill now point at the new file. `make all` green.

## build/ reorganised; three accepted documents fixed for the new style (2026-10-08)
- `build/<temat>/<subtemat>.*` now holds only the 16 accepted documents, all re-rendered with the current `matgraph.cls`; stale material moved to `build/_old/`; `build/README.md` is the manifest (not tracked: build/ is gitignored).
- Three accepted documents failed the new QA gates and were fixed as layout-only change requests, then re-accepted: `definicja-liczb-naturalnych-calkowitych` (rev 3, `\mg@needspace` before a colon lead-in), `definicja-i-sposob-liczenia-nww-nwd` (rev 6, one phrase in ex5), `dzialania-na-zbiorach` (rev 4, closing sentence merged, tip moved before ex4, back to 6 pages). `scripts/qa_report.py` is green on all 16.
- Open: `definicja-pierwiastka` still has manual `\newpage`; known class defects (cancel marks, minus spacing in |-5|); standing-rule candidate "introduce a concept factually, from the essence" awaits the human's yes.
