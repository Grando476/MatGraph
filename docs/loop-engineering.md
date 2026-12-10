# Loop engineering (future autonomous operation)

> Metadata: reference doc. The whole-pipeline loop is **documented, not wired** — the harness is
> manual-driven (decided 2026-07-11). One slice is wired: the **one-console workflow**
> (`/author-loop`, fix loop since 2026-10-05, first authoring and acceptance since 2026-10-06) below.

Based on Lecture 13 of *Learn Harness Engineering*. Describes how this harness would move from
manual, step-by-step operation to an autonomous loop.

## The core loop

1. **Goal** — the desired end state (e.g. "all `content`-tier features in `feature_list.json`
   are `passing`").
2. **Verification** — how completion is proven: `make check` + `make qa`, and per-feature
   verification commands.
3. **Stopping condition** — when to halt (all target features `passing`, or a blocker recorded
   in `state/PROGRESS.md`).

## Maker / checker separation (non-negotiable)

A model grading its own work is untrustworthy. The **generator** (maker) produces LaTeX; an
**independent verifier** (checker) — a different agent/model — grades it against
`state/evaluator-rubric.md`. In this repo the checker is realised as Tier 2 content QA
(`src/mathpdf/qa/`) and, for the quality layer, a separate review pass (e.g. `/code-review` or
a dedicated judge sub-agent). The maker never approves its own output.

## Building blocks (adopt incrementally)

- **External state** — `state/` markdown + `feature_list.json` + git history hold memory
  outside any single conversation. *(Already in place.)*
- **Skills** — encapsulate project context so it need not be re-explained.
- **Sub-agents** — split maker from checker.
- **Worktrees** — isolate parallel agents' file space.
- **Automations** — cron / `/loop` / webhooks to wake the loop on a schedule.
- **Connectors** — let the loop touch real tools (issue trackers, storage).

## Silent costs to watch when running unattended

Verification debt (skipping machine-checkable proof), comprehension rot (losing understanding
of the code), cognitive surrender (avoiding judgement), token blowout (context growth). Start
small: one goal, one scheduled task, one memory file.

## One console (wired 2026-10-05, extended 2026-10-06): `/author-loop`

The slice of the loop that actually runs, and the **standard way to produce a subtemat**. For one
subtemat it runs, from a single console: (first authoring only) *author plan -> human approves ->
author write*; then *independent evaluation*, then *author fix round -> independent evaluation*
until the checker says PASS, with a budget of **3 fix rounds** (`MAX_FIX_ROUNDS`,
`src/mathpdf/qa/author_loop.py`); then the human's review and acceptance in the same console.
The console is a pure orchestrator: it spawns every role as a fresh subagent and never writes or
grades content, so it stays independent of the document and may run `/evaluate <stem> review`
itself. (Before 2026-10-06 first authoring and acceptance needed their own sessions, because the
authoring happened in the main session and tainted it for grading.)

**Why subagents solve the independence problem.** The maker/checker rule (CLAUDE.md constraint 5)
is about *context*, not about the human typing `/clear`: the checker must not see the author's
reasoning. A subagent starts cold, so each role runs as a **new** subagent that receives only the
subtemat stem. Findings travel through the artifacts the roles already use (`<stem>.evaluation.md`,
`state/subtemat-register.json`), never through the orchestrator's prose.

**Controls that keep it honest (machine-checked, `scripts/author_loop.py`):**

| Control | How |
|---|---|
| Next step is not a judgement call | `next` maps the register entry to `first_authoring` / `evaluate` / `fix_round` / `stop_pass` / `stop_accepted` |
| Checker did not edit the artifact | `digest` (sha256 of `.tex` + sidecar) is taken before the checker runs and compared after; a change voids the verdict |
| Fresh checker every round | never `SendMessage` into an earlier checker (it would remember its old findings) |
| Maker and checker never overlap | strictly sequential; parallel `lualatex` runs OOM-crashed WSL |
| Bounded | 3 fix rounds, then escalate to the human with the open findings |

**What stays human, on purpose.**
- *The plan of a first authoring*: the plan subagent writes nothing and returns a plan; the
  orchestrator relays it **verbatim**, the human approves or steers, and only then does the write
  subagent start. The human's own words reach the register as `decision` notes, unedited.
- *Acceptance*: an explicit yes via `/evaluate <stem> review`, which the loop starts by itself in the same console once the
  automated rounds end (PASS, or budget spent with a valid evaluation), without asking first. A green verdict never implies it.
- *Decisions the maker cannot make*: a finding that contradicts a recorded `decision` or standing
  rule, a missing diagram component, an unverifiable answer. The author subagent then changes
  nothing and returns `RESULT: needs-human`; the loop stops.
- Opinions: in automated mode the evaluator skips the human-review step (§8), so no `human_notes`
  are written; that step runs later, when the human takes the PASS (`/evaluate <stem> review`).

**Known limit.** The independence is of *context*, not of *model*: maker and checker are the same
model family and can share blind spots. The human acceptance remains the last gate.
