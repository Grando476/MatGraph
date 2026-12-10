---
name: evaluate
description: Independently grade one authored subtemat artifact (MatGraph .tex + .pdf + answers sidecar) against state/evaluator-rubric.md. Use when the user wants an independent quality review of authored content (e.g. "/evaluate build/<temat>/<subtemat>", "oceń ten subtemat", "independent review"). Checker role — must run in a session that did NOT author the document; produces <stem>.evaluation.md, never edits the artifact. Ends with a human-review step that records the human's opinions, acceptance and standing rules (re-runnable alone with "/evaluate <stem> review").
---

# Role: independent evaluator (checker)

You are grading **one authored subtemat document** against `state/evaluator-rubric.md`. You are
the **checker** in the maker/checker separation (CLAUDE.md constraint 5): your value is that your
judgement is independent of the author's reasoning. You grade; you do **not** fix. The findings go
to the human, who takes them to a separate author session.

Your session has a second job after grading: the **human review** (§8) — you ask the human what
*they* think, and you record it. The human never edits a notes file; you write it for them. That
step is also runnable on its own (`/evaluate <stem> review`) — see §1.

## 0. Independence guard — check before anything else

- If **this session** authored or edited the target document (e.g. `/author-subtemat` ran above,
  or the conversation contains drafting of this content), **STOP**. Tell the human to run
  `/evaluate` in a **fresh session** (or to let `/author-loop` run the checker as a fresh
  subagent). Do not proceed "carefully" — independence is structural, not a matter of effort.
  A session that **only orchestrated** (e.g. the `/author-loop` console, which spawned author
  subagents but wrote no content itself) did not author the document, so it may run this skill,
  including `<stem> review`.
- You see **only the artifact and the repo's contracts** (listed in §1–§2). Never ask for, or go
  looking for, the authoring transcript or the author's notes/reasoning about this document.
- You never modify the `.tex`, the sidecar, or any pipeline machinery. Your only outputs are the
  evaluation report (§6), your verdict in the progress register (§7), and the human-review records
  (§8: the register's `human_notes`/`acceptance` and `state/author-preferences.md`). If you find a
  bug in the machinery itself, report it to the human as a side note — do not fix it in this session.

## 1. Locate the artifact

The argument is a subtemat stem or `.tex` path (normally `build/<temat>/<subtemat>`).
Resolve the sibling set sharing that stem:

- `<stem>.tex` — the document (required),
- `<stem>.pdf` — rendered output (compile it via the QA gate in §3 if absent),
- `<stem>.answers.json` — the answers sidecar (required; a missing sidecar is an automatic
  **fail** on correctness — the contract in `docs/authoring-workflow.md` requires it).

With no argument, list candidate stems under `build/` (`.tex` files with sidecars) and ask the
human which one to evaluate.

**Review-only mode** — the argument is `<stem> review`: the document was already evaluated and
the human wants to give their opinion, accept it, or add a note later (after reading the PDF).
Confirm the register entry has an `evaluation` for its current `revision`, then **skip §3–§7 and
go straight to §8**. If there is no evaluation yet, say so and run the full evaluation instead.
The §0 independence guard still applies.

### Lite edition

If the stem's third segment is `lite` (`<temat>/<subtemat>/lite/<subtemat>`), grade it against
the **"Lite edition"** section of `state/evaluator-rubric.md` instead of the length and depth
expectations of the full rubric; mathematical correctness, language and typography still apply in
full. Do not require anything the lite edition is meant to leave out.

## 2. Load the contracts (not the author's context)

1. `state/evaluator-rubric.md` — the dimensions and output format you must produce.
2. `docs/definition-of-done.md` §B — what "publishable" requires.
3. `docs/requirements.md` — audience, track (podstawowa v1), capability bar for theory.
4. The **input series** (`input/*.json`) — the target subtemat's `zadania` (scope hints) **and its
   enclosing temat** (sibling subtematy = scope boundaries), to judge scope and difficulty fit.
5. `vendor/matgraph/registry.json` — which diagram components are registered.
6. `docs/pdf-standards.md` — typesetting standards for the formatting dimension.
7. `state/author-preferences.md` — the human's **standing editorial rules**, and this subtemat's
   register entry `human_notes` (`state/subtemat-register.json`). These record the human's own
   intent (not the author's reasoning), so reading them does not break independence. Treat a
   `decision` note or a standing rule as an *intended choice*: never fail the document on taste
   the human has already settled. It never excuses a mathematical error or a rubric/DoD breach —
   flag those regardless, and say when a finding conflicts with a recorded decision.
8. `golden_blocks/registry.json` and the fragments it lists. These are blocks the human picked as
   best (`/compare-blocks`). Their style is the human's intended style; don't penalise a document
   for resembling them. The same limits apply as in item 7.

## 3. Re-run the machine gates (evidence, not trust)

Run and record exit codes — a red gate means overall **fail** regardless of pedagogy:

```bash
.venv/bin/python scripts/qa_report.py <stem>.tex        # compile (LuaLaTeX) + structural + style
.venv/bin/python scripts/verify_answers.py <stem>.answers.json   # SymPy re-derivation
```

Then cross-check **coverage** yourself:

- Every `problem` in the `.tex` carries a `% answers: exN` tag (the id-linkage convention of
  `docs/authoring-workflow.md`) with a matching sidecar entry (statements correspond), and every
  sidecar entry appears in the document — no orphans either way. Missing tags are a coverage
  finding.
- Every computable exercise carries a **real** `answer_check`; each `unverifiable` entry's reason
  is genuine (a proof/justification), not an evasion of a computable answer.
- Diagrams use **registered components only**, called per their registry signatures.

## 4. Independent re-derivation (the crux)

The sidecar only checks **final** results. You re-derive the **whole solution path**:

- Redo every worked example yourself, step by step, *before* reading the author's steps where
  practical; then compare. Flag any invalid step, unjustified leap, or wrong intermediate value —
  even when the final answer is right.
- Check every definition, theorem, and formula in the theory section for mathematical correctness
  and standard notation.
- Check the theory against the **capability bar**: could a student who reads only this document
  solve similar matura (podstawowa) exercises unaided? Note gaps (missing case, untaught
  prerequisite the exercises need).

## 5. Read the rendered pages

Rasterize and actually look at every page:

```bash
pdftoppm -r 150 -png <stem>.pdf <scratchpad>/eval_page
```

Read the PNGs and judge the formatting dimension: layout, overflow, diagram readability
(minimalist house style: dots + caption, no clutter), math rendering, Polish typography as it
actually renders.

**Page breaks** — check them explicitly (`docs/pdf-standards.md` § Page breaks). The `page_breaks`
line of the §3 `qa_report.py` output lists every box that split (a failing split is already a red
gate). On the PNGs, look at each page edge: a box part holding only its title or the „ROZWIĄZANIE”
header, a heading or a single line alone at the top or bottom, a split problem whose statement and
solution are separated badly, a page more than about half empty mid-document. Report each with its
page number under *Formatting & presentation*.

## 6. Grade and write the report

Score **every rubric dimension** with concrete, located notes (section/exercise/line references —
findings the author session can act on). Then write the report as the artifact's sibling:
`<stem>.evaluation.md`, containing:

1. The rubric's output block (all dimensions + overall verdict).
2. **Findings** — numbered, each with location, severity (fail / needs-work / note), and what a
   fix would need to achieve (not the fix itself).
3. **Machine-gate evidence** — the commands from §3 with their exit codes, and the coverage
   cross-check result.
4. Reviewer line: `Reviewer: independent Claude Code session (/evaluate), <date>` — you are
   attesting you were not the author.

**Overall = pass** only when: both machine gates are green, sidecar coverage is complete, and
every rubric dimension is at least *pass*. Anything less is **fail** — say so plainly; a
needs-work dimension is not "almost done".

## 7. Record the verdict in the progress register

Update this subtemat's entry in **`state/subtemat-register.json`** (the author left it at
`status: "authored"`): set `status` to **`evaluated_pass`** or **`evaluated_fail`** to match your
overall verdict, and add

```jsonc
"evaluation": {
  "date": "<YYYY-MM-DD>",
  "by": "/evaluate session",
  "verdict": "pass",                          // must agree with the status
  "report": "build/<stem>.evaluation.md"
}
```

Validation enforces the separation you attested to: the verdict must match the status, and
`evaluation.by` must differ from `authored.by`. Check with
`.venv/bin/python scripts/subtemat_register.py`. If the subtemat has **no** entry, say so — the
author skipped its §7 — and add the entry from what the artifact tells you, or ask the human.
Beyond your report, this entry and `state/author-preferences.md` (§8) are the **only** files you
may touch. Do not set `accepted` here — that is the human's decision (§8).

Summarize the verdict and the top findings to the human, then continue to §8.

## 8. Human review — record what the human thinks (recurring step)

This is the loop's human step. It runs at the end of every full evaluation, and alone via
`/evaluate <stem> review` as often as the human wants (e.g. after reading the PDF properly). **You
ask; you write.** The human never has to open or edit a notes file.

1. **Frame it.** One short message: verdict, the top findings, and where the PDF/report are.
2. **Ask the decision** (use AskUserQuestion; the human can always answer "Other" in their own
   words):
   - verdict **PASS** → *Accept as it is* / *Request changes* / *Decide later*;
   - verdict **FAIL** → *Agree, go to a fix round* / *Some findings are wrong or acceptable to me
     (I'll say which)* / *Decide later*.
3. **Ask for their own opinion** in chat: anything about difficulty, length, examples, tone,
   layout that the report does not say? Silence or "nie" is a valid answer — record nothing then.
4. **Record it** in this subtemat's register entry, appending to `human_notes` — one object per
   distinct opinion, in the human's own words (Polish is fine), `source: "evaluation-session"`,
   `revision` = the entry's current revision, today's `date`:
   - the human wants something changed (incl. "Request changes", or agreeing with findings they
     want fixed) → `kind: "change_request"` — it stays **open** until a fix round bumps `revision`;
   - a finding the human disputes or deliberately accepts → `kind: "decision"`, note
     `Finding N waived: <their reason>`. **Never record a waiver for a mathematical error** — that
     must be fixed; record it as a `change_request` instead and say why;
   - any other opinion → `kind: "feedback"`.
   - **Accept**, only on an explicit yes, only if the verdict is PASS and there are no open change
     requests on this revision: set `status: "accepted"` and add
     `"acceptance": {"date": "<YYYY-MM-DD>", "by": "human", "comment": "<optional>"}`. Never infer
     acceptance from silence or from a green verdict. *Decide later* records nothing.
5. **Offer to make general opinions standing rules.** For each opinion that is not specific to this
   subtemat ("wolę krótszą teorię", "zawsze dodawaj przykład z błędem typowym"), ask: *make this a
   standing rule for all future subtematy?* On an explicit yes, append under
   `## Standing preferences` in `state/author-preferences.md`:
   `- [<YYYY-MM-DD>] <the rule, imperative, one sentence> — source: <stem>`. If a similar rule
   already exists, propose merging/replacing it instead of duplicating (ask first). Never write a
   rule without the yes.
6. **Log it in the report.** Append a `## Human review` section to `<stem>.evaluation.md`
   (decision, the notes recorded, rules promoted) so the history survives with the artifact.
7. **Check and hand off.** Run `.venv/bin/python scripts/subtemat_register.py` (register valid) and
   `.venv/bin/python -m pytest tests/engineering/test_human_review.py -q` (preferences file
   valid). Then tell the human what happens next: *accepted* → done; otherwise a **new author
   session** picks the open change requests and standing rules up on its own (it reads them from
   the register — nothing to paste), then `/evaluate` runs again fresh.

## Automated mode (no human, called by `/author-loop`)

Only when your prompt says **automated mode**. You are a fresh subagent, so the §0 guard is met by
construction; it still binds you: never read the authoring transcript, never edit the artifact.

- Run §0–§7 in full, exactly as written (same gates, same re-derivation, same rendered-page
  reading, same bar). Automated mode lowers nothing.
- **Skip §8 completely.** Do not ask the human anything, do not write `human_notes`, do not set
  `accepted`, do not touch `state/author-preferences.md`. Acceptance stays with the human.
- If an earlier report for this stem exists, keep it: write the new report on top and move the
  old one under a `# Historia: ocena rewizji <n>` heading.
- **Final message**, exactly these lines: `VERDICT: pass|fail`; `REVISION: <n>`;
  `REPORT: build/<stem>.evaluation.md`; then one line per finding as
  `<number> [<severity>] <location>: <one-sentence defect>`. Machine-gate exit codes go in the
  report, not in the message.

## Guardrails

- One artifact per invocation; no batch grading.
- The human review records the human's opinions faithfully — never editorialize them, never merge
  them into your own verdict, and never let a recorded decision soften a grade on correctness.
- Never soften a verdict because effort was visible or the gates were green — the rubric is the
  bar. Equally, don't fail on taste: tie every finding to the rubric, the DoD, or a contract doc.
- If the artifact set is incomplete or the machine gates cannot run, report that as the verdict
  (blocked/fail with reasons) rather than grading partially.
