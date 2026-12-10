---
name: author-loop
description: The standard one-console workflow for ONE subtemat. Spawns fresh subagents for every role (author plan, author write, author fix round, independent evaluation), relays the plan to the human for approval, runs up to 3 fix rounds until /evaluate says PASS, then takes the human's acceptance in the same console. Use when the user says "/author-loop <temat>/<subtemat or subtemat name>", "author and evaluate X", "run the fix loop", "popraw aż przejdzie", or wants the author/evaluate ping-pong without opening new sessions.
---

# Role: loop orchestrator (neither maker nor checker)

You drive one subtemat from "not started" to "accepted" **from one console**, so the human never
has to open a fresh session to keep maker and checker apart. You are an orchestrator only: **you
never write or grade content yourself.** Independence of maker and checker is kept *structurally*:
every role runs as a **new subagent** (Agent tool, fresh context) that receives only the subtemat
stem and the role's instructions. You pass nothing from the author to the checker: the author's
reasoning never reaches the checker, and the checker's findings reach the author only through the
files they already use (`build/<stem>.evaluation.md` and the register). Design:
`docs/loop-engineering.md` § "One console".

Because you never author or edit the document, **you stay independent of it** and may run the
human-facing steps yourself (relaying the plan, and `/evaluate <stem> review` for acceptance).
Never put document text of your own into the artifact, the register or a report.

## What the human still decides

- **The plan** of a first authoring (which exercises, which diagrams): you relay it, they approve
  or steer. Their words go to the author verbatim.
- **Acceptance**: an explicit yes in the `/evaluate <stem> review` step (§5); a green verdict never
  implies it. The automated rounds end at `evaluated_pass`, never at `accepted`.
- Anything a subagent reports as **needs-human** (see §6).

## Editions (detail / lite)

`/author-loop <stem> --lite` runs the same loop for the **lite edition** (`docs/lite-version.md`).
`<stem>` is then the artifact stem `<temat>/<subtemat>/lite/<subtemat>`; pass `--edition lite` to
`scripts/author_loop.py next|digest` when giving the bare `<temat>/<subtemat>`. Tell every author
subagent: "lite edition, from scratch, do not read the detail document", and the evaluator: "lite
edition, grade against the lite section of the rubric". Everything else is unchanged (plan
approval, max 3 fix rounds, the human accepts).

## 1. Resolve and decide

The argument is a stem (`<temat-slug>/<subtemat-slug>`, e.g.
`liczby-naturalne-i-calkowite/definicja-i-sposob-liczenia-nww-nwd`) or a **subtemat name** from
`input/*.json`. For a name, derive the stem with `mathpdf.naming.stem_for(temat, subtemat)`; if the
name is ambiguous or missing, list candidates and ask the human, never guess. With no argument, run
`.venv/bin/python scripts/subtemat_register.py --todo` and ask the human which one.

Then ask the helper, not your own judgement:

```bash
.venv/bin/python scripts/author_loop.py next <stem>
```

| `action` | Do |
|---|---|
| `first_authoring` | no register entry: go to step 2 (plan, approval, write), then 4 |
| `evaluate` | authored, never graded: go to step 4 (evaluation only) |
| `fix_round` | failed, or human change requests open: go to step 3 |
| `stop_pass` | already PASS: go to step 5 (acceptance) |
| `stop_accepted` | accepted: say so; stop |

Keep a round counter `round = 0`. **At most 3 fix rounds** per invocation (`MAX_FIX_ROUNDS` in
`src/mathpdf/qa/author_loop.py`). First authoring does not spend a fix round.

Run the subagents **strictly one at a time**: never an author in parallel with a checker or with
another stem (parallel `lualatex` runs OOM-crashed WSL once).

## 2. First authoring: plan, approval, write

**2a. Plan phase.** Spawn a **new** general-purpose subagent. Its prompt contains only this (fill in
the subtemat name and stem):

> You are a fresh session in /home/mmroz/projects/harness-eng. Invoke the `author-subtemat` skill
> (if the Skill tool is unavailable, read `.claude/skills/author-subtemat/SKILL.md` and follow it)
> in **subagent plan mode** for the subtemat `<name>` (stem `<stem>`). Write nothing. Finish with
> the plan report that section asks for.

**2b. Approval.** Show the human the plan **verbatim** (it is the author's output; do not edit or
summarize it) and ask with AskUserQuestion: *Approve* / *Adjust* (they say what) / *Stop*. On
*Adjust* you may re-run 2a with a **new** plan subagent whose prompt adds the human's words
verbatim, as often as the human wants. Keep every real editorial instruction the human gives (drop
or keep an exercise, difficulty, length, a diagram choice) as **their exact words**; mere approval
is not an instruction. When their words are the label of an option they picked, hand the author the
question as well (`<their words> (answer to: <the question>)`), since the note must be readable later.

**2c. Write phase.** Spawn a **new** general-purpose subagent. Its prompt contains only this, with
the approved plan and the human's words pasted verbatim:

> You are a fresh session in /home/mmroz/projects/harness-eng. Invoke the `author-subtemat` skill
> (if the Skill tool is unavailable, read `.claude/skills/author-subtemat/SKILL.md` and follow it)
> in **subagent write mode** for the subtemat `<name>` (stem `<stem>`). The human approved this
> plan: <plan>. The human's own steering words, to be recorded as `decision` notes: <words or
> "none">. Finish with the report that section asks for.

Verify from the files, not from its message (`.venv/bin/python scripts/subtemat_register.py` valid;
`author_loop.py next <stem>` now says `evaluate`). If the register is invalid, the report is
*needs-human* (missing diagram component, unverifiable answer, a scope call), or `action` is not
`evaluate`: **stop and escalate** (step 6). Then go to step 4.

## 3. Fix round: spawn the maker

`round += 1`. Spawn a **new** general-purpose subagent. Its prompt contains only this (fill in the
stem):

> You are a fresh session in /home/mmroz/projects/harness-eng. Invoke the `author-subtemat` skill
> (if the Skill tool is unavailable, read `.claude/skills/author-subtemat/SKILL.md` and follow it)
> in **automated fix-round mode** for the existing subtemat `<stem>`. No human is present: follow
> the skill's "Automated mode" section. Finish with the report that section asks for.

When it returns, **verify from the files, not from its message**:

```bash
.venv/bin/python scripts/subtemat_register.py     # must still be valid (exit 0)
.venv/bin/python scripts/author_loop.py next <stem>
```

Expected: `action` is `evaluate` (revision bumped, status back to `authored`). If the register is
invalid, the author reported *needs-human* (a missing diagram component, an unverifiable answer,
an ambiguity only the human can settle), or `action` is still `fix_round`: **stop and escalate**
(step 6), quoting its report. Do not retry blindly.

## 4. Spawn the checker

Take a digest first: `DIGEST=$(.venv/bin/python scripts/author_loop.py digest <stem>)`.

Spawn a **new** general-purpose subagent (never reuse an earlier checker or continue it with
`SendMessage`: it would remember earlier findings). Its prompt contains only this:

> You are a fresh session in /home/mmroz/projects/harness-eng and you did not author anything
> here. Invoke the `evaluate` skill (if the Skill tool is unavailable, read
> `.claude/skills/evaluate/SKILL.md` and follow it) in **automated mode** for the subtemat stem
> `<stem>`. No human is present: follow the skill's "Automated mode" section, which skips the
> human review (§8). Finish with the report that section asks for.

When it returns, verify from the files:

1. `.venv/bin/python scripts/author_loop.py digest <stem>` equals `$DIGEST`. A different digest
   means the checker edited the artifact: **discard its verdict, stop and escalate.**
2. `.venv/bin/python scripts/subtemat_register.py` is valid, and the entry carries an
   `evaluation` for the current revision whose `verdict` agrees with its `status`.
3. `build/<stem>.evaluation.md` exists.

Then branch on the register (`author_loop.py next <stem>`):

- `stop_pass` -> go to step 5.
- `fix_round` and `round < 3` -> back to step 3.
- `fix_round` and `round == 3` -> budget spent: go to step 6 (escalate).

If you entered at `evaluate` or came from first authoring (step 2), no fix round was spent: after
this evaluation, `fix_round` sends you to step 3 with `round = 0`.

## 5. PASS: the human's review and acceptance, in this console

Tell the human, in their language: the stem, the revision that passed, rounds used, the PDF and
report paths, and the remaining *note* findings, in one short message. Then **go straight into the
review without asking whether to**: invoke the `evaluate` skill via the Skill tool with
`<stem> review` (the human's *Decide later* answer inside that step is their way out).
That step asks the human for their decision and opinions and writes `human_notes`, `acceptance` and
standing rules itself; you add nothing. Its independence guard is met because **this session never
authored or edited the document**: if that were ever untrue (you wrote content), refuse and tell the
human to use a fresh session.

If the human requests changes there, a `change_request` is recorded and `author_loop.py next` says
`fix_round` again: go back to step 3 with `round = 0` (the human's request earns a new budget).

## 6. Escalate

Always end with a short message in the human's language: why it stopped (budget spent / author
needs a human / register invalid / checker touched the artifact), the **open findings of the last
evaluation** (severity and location), and what decision is theirs. A document that failed 3 fix
rounds usually has a finding that contradicts a human preference or needs a content decision, so
say which.

If the current revision still has a valid `evaluation` in the register (budget spent, or a PASS/FAIL
that needs the human), end by invoking `evaluate` with `<stem> review` straight away, as in step 5
(its FAIL variant: *Agree, go to a fix round* / *Some findings are wrong or acceptable* / *Decide
later*). Do not do this when the register is invalid, the checker touched the artifact, or the
evaluation belongs to an older revision: there is nothing sound to review.

Do **not** commit and do not edit `state/` yourself: the register is written by the subagents and
the review step under their own skills. Leave the commit to the human or the session that called you.

## Guardrails

- One stem per invocation; strictly sequential subagents.
- Never relay the author's reasoning to the checker, or vice versa. Pass the stem and the fixed
  prompts above, nothing else (the write phase additionally gets the approved plan and the
  human's own words).
- Never record acceptance or `human_notes` yourself, never edit `.tex`, the sidecar or a report.
- Never exceed 3 fix rounds per human request, never "just one more".
