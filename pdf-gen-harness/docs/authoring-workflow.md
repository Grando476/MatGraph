# Authoring workflow — Claude-Code-driven generation

> STATUS: **adopted 2026-07-11.** Supersedes the earlier "autonomous Claude API generator" design
> in `docs/requirements.md` §5. The pipeline's **generate stage is a human-supervised Claude Code
> session**, not an external LLM API call. No `anthropic` SDK, API keys, or per-token cost model.

## Why

Matura teaching content is correctness- and pedagogy-sensitive, and the human wants direct control
over the produced text. Driving generation through Claude Code (a supervised session) trades
autonomous scale for **human editorial control + the repo's existing verification backstop**. It
also fits what this repo is: a harness that keeps an AI coding agent reliable — here that harness
(feature list, clean-state, two-tier QA, diagram registry, DoD) keeps the *author* honest and its
output verified.

## Roles (maker / checker separation preserved)

- **Author** (maker) — the `/author-subtemat` skill (`.claude/skills/author-subtemat/SKILL.md`).
  Produces the `.tex` + answers sidecar for one subtemat, human-in-the-loop.
- **Evaluator** (independent checker) — the `/evaluate` skill (`.claude/skills/evaluate/SKILL.md`).
  A **separate** session (or a fresh subagent, see below) that sees only the finished artifact +
  `state/evaluator-rubric.md`, never the authoring transcript, so its grade stays independent (it refuses to run in the session that
  authored the document). Re-runs the machine gates, re-derives the math, grades every rubric
  dimension, and writes `<stem>.evaluation.md` next to the artifact. The author never grades its
  own pedagogy.
- **Orchestrator** — the `/author-loop` skill (`.claude/skills/author-loop/SKILL.md`). Writes and
  grades nothing itself: it spawns fresh subagents for every role (author plan, author write,
  author fix round, evaluator) of one subtemat, relays the plan to the human, and takes the human's
  acceptance. This is the **standard workflow** (see § One console); `/author-subtemat` in your own
  session remains the interactive fallback.

## What the author produces (hybrid output)

Per subtemat, as sibling files sharing one stem (matches requirements §3):

1. **`build/<temat>/<subtemat>/<edition>/<subtemat>.tex`** — the human-editable deliverable, MatGraph LaTeX
   (LuaLaTeX), house style, MatGraph environments only, diagrams via registered components.
2. **`build/<temat>/<subtemat>/<edition>/<subtemat>.pdf`** — rendered output.
3. **`build/<temat>/<subtemat>/<edition>/<subtemat>.answers.json`** — the machine-checkable **answer sidecar**
   (contract below), so the
   independent verifier can re-derive each invented exercise's final result. This is what keeps
   correctness earnable (requirements §6) even though a human/Claude Code, not a symbolic engine,
   wrote the solution.

### Output naming — path segments are ASCII slugs

`<temat>` and `<subtemat>` (there is no dział level in paths) are **slugs** of the input names: lowercase; Polish
diacritics transliterated (`ą→a ć→c ę→e ł→l ń→n ó→o ś→s ź→z ż→z`); every other run of
non-alphanumeric characters (spaces, punctuation) becomes a single `-`; no leading/trailing `-`. Each segment is **at most 50 characters** (`naming.MAX_SLUG_LEN`): a longer
slug is cut back to the last whole word that fits (a single word over 50 is hard-cut), so concept-list
subtemat names still get a short path. Two subtematy of one temat must not collapse to the same
slug — a test guards this against every input file; if a new input collides, rename one.
The original Polish names (with diacritics) live *inside* the document, never in the path.

> Example: temat „Potęgi”, subtemat „Notacja wykładnicza” →
> `build/potegi/notacja-wykladnicza.{tex,pdf,answers.json}`
> Long: „Definicja liczb naturalnych, całkowitych, wielokrotności, podzielności, …” →
> `definicja-liczb-naturalnych-calkowitych`

### Exercise id linkage (`.tex` ↔ sidecar)

Every worked exercise in the `.tex` is tagged with a comment **directly above its `problem`
environment**:

```latex
% answers: ex1
\begin{problem} ... \end{problem}
```

Ids are `ex1, ex2, …` in document order and must match the sidecar's `exercises[].id` **1:1 —
no orphans in either direction**. This is what lets the evaluator (and future tooling)
cross-check coverage mechanically.

## Progress register (`state/subtemat-register.json`)

The workflow above is only auditable if someone records where each subtemat got to. That is the
**subtemat register** — the system-of-record for *content* progress, as `state/feature_list.json`
is for *harness* progress.

```
(absent)  ──/author-subtemat──▶  authored  ──/evaluate──▶  evaluated_pass ──human──▶ accepted
                                    ▲                  └─▶  evaluated_fail
                                    └──── fix round (revision + 1) ────┘
```

- **`authored`** — the `.tex` + `.pdf` + sidecar triple exists and the machine gates are green;
  awaiting the independent checker. Written by the author session (skill §7).
- **`evaluated_pass` / `evaluated_fail`** — the `/evaluate` overall verdict, with the report path.
  Written by the evaluator session (skill §7), never by the author.
- **`accepted`** — the human's sign-off after a PASS, recorded by the `/evaluate` human-review step
  (below). Set only on an explicit human yes, and only with no open change requests.
- **not started** — no entry. Deliberately *not* pre-populated: the register records only work
  that happened, and `scripts/subtemat_register.py` derives what is left by diffing against the
  real `input/*.json` curriculum. The file can therefore never claim progress that was not made.
- **Fix round** — a failed document (or a passed one with open human change requests) goes back to
  an author session, which bumps `revision`, resets `status` to `authored`, and drops the stale
  `evaluation`/`acceptance`. `human_notes` are kept — they are the history.

Validation (`src/mathpdf/qa/subtemat_register.py`, F10) enforces the things a human would
otherwise have to remember: the `stem` must equal the slug path derived by the naming rule above;
the `(temat, subtemat)` pair must exist in the named series; an evaluated entry's `verdict` must
agree with its `status`; `evaluation.by` must differ from `authored.by` — maker/checker
separation, visible in the record itself; and an `accepted` entry needs an `acceptance` block, a
PASS evaluation, and no open change requests. Report with `make progress`.

## One console (standard workflow)

A subtemat goes from "not started" to `accepted` from a single console, no fresh sessions:
`/author-loop <stem or subtemat name>` spawns an author subagent in **plan mode** (writes nothing),
shows you the plan verbatim for approval, spawns the author in **write mode** with the approved plan
and your words, then a fresh evaluator subagent, then up to 3 fix rounds until PASS (design and
controls: `docs/loop-engineering.md` § "One console"). The register lifecycle above is unchanged.
At PASS the orchestrator offers the human review in the same console (`/evaluate <stem> review`):
it may run it because it never authored the document. Independence is of *context*, not of
console.

## Human review — how the human's opinions enter the loop

The maker/checker pair alone would leave the human as a courier. Their voice is therefore recorded
by the agents, never in a file the human maintains:

- **`human_notes`** on the register entry: `{date, source, kind, revision, note}`.
  `source` is `author-session` (steering decisions the author session saw) or `evaluation-session`
  (captured by the review step). `kind` is `decision` (a settled choice, or a finding the human
  waived — never for a maths error), `change_request` (must be addressed; **open** until a fix
  round bumps `revision`) or `feedback`.
- **`acceptance`** `{date, by: "human", comment?}` with status `accepted`. Validation refuses it
  without a PASS evaluation or with open change requests.
- **`state/author-preferences.md`** — recurring opinions the human promoted to **standing rules**
  (`- [date] rule — source: stem`). Every author session reads it; the evaluator treats it as
  intended choices. Validated by `src/mathpdf/qa/preferences.py`.

**The step:** `/evaluate` §8 runs at the end of every evaluation. The agent asks the human for the
decision (accept / request changes / decide later, or agree / dispute findings on a FAIL) and their
own opinions, writes the notes, offers to promote general opinions to standing rules, and logs it
in the report. It is **recurring**: `/evaluate <stem> review` re-runs only this step later. The
next author session reads the open change requests, decisions and rules from the register — the
human does not paste anything. The evaluator reads `decision` notes and rules so it does not fail
choices the human already made, but correctness findings can never be waived.

## Answer-sidecar contract (`<subtemat>.answers.json`)

```jsonc
{
  "subtemat": "Notacja wykładnicza",        // must match the document
  "track": "podstawowa",
  "exercises": [
    {
      "id": "ex1",                           // stable id, referenced from the .tex comment
      "statement": "Oblicz 2^3 · 2^5.",      // short restatement (human/verifier readable)
      "final_answer_tex": "$2^{8}$",         // the answer as shown in the solution
      "answer_check": {                       // how the verifier re-derives it (one of the kinds)
        "kind": "sympy_equiv",
        "expr": "2**3 * 2**5",
        "expected": "2**8"
      }
    }
  ]
}
```

### `answer_check` kinds

| `kind` | Fields | Verifier re-derives by… |
|---|---|---|
| `sympy_equiv` | `expr`, `expected` | `simplify(expr - expected) == 0` (symbolic equality) |
| `numeric` | `expr`, `value`, `tol` (default 0) | evaluating `expr` and comparing to `value` within `tol` |
| `set_equiv` | `expr`, `expected` | interval/set equality (e.g. `Interval`/`Union`) — for przedziały, nierówności |
| `equation_solutions` | `equation`, `var`, `expected` | `solveset`/`solve` of `equation` for `var` equals `expected` set |
| `unverifiable` | `reason` | not machine-checked — **flagged for the human**, never counted as verified |

- Expressions are **SymPy syntax** (`**` for powers, `sqrt(...)`, `Rational(1,2)`, `oo`, `Interval(a,b)`).
- Every computable exercise MUST carry a real check; `unverifiable` is an explicit, surfaced escape
  hatch, not a default.

## The QA gate on authored content (unchanged tooling)

Authored content is gated by the **same Tier-2 QA** we already have:

- **compile** (LuaLaTeX) + **structural** + **house-style** checks — `make qa` / `scripts/qa_report.py`.
  House style covers raw colours, `\definecolor` in the body, and **long dashes** (`—` / `---`
  in the document body, a standing author preference). `\square` is safe to use: the class
  aliases it to `\mdlgwhtsquare` (unicode-math has no `\square`).
- **registered diagrams** must match their golden — `scripts/qa_diagrams.py`.
- **answer verification** — the SymPy verifier (`mathpdf.qa.verify_answers`, runner
  `scripts/verify_answers.py`, wired into `make qa`) reads the sidecar and re-derives each
  `answer_check`; failures exit non-zero, `unverifiable` entries are surfaced as WARN — reported,
  never silently shipped. Canonical fixture: `samples/answers/sample.answers.json`.
- **independent pedagogy review** — the `/evaluate` skill (fresh session) against
  `state/evaluator-rubric.md`; verdict + findings land in `<stem>.evaluation.md`.

A subtemat document is **done/publishable** only when its DoD §B items all hold — see
`docs/definition-of-done.md`.

## Not in scope of this change

The diagram-library growth plan, the registry, and the lualatex QA path are unchanged and remain
central — they are the backstop this workflow relies on. Growing the diagram library is still the
governed seed → register → golden process (`docs/diagram-library.md`).
