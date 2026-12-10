# Diagram library (harness side)

The MatGraph class and diagram components are **not part of this repository any more**. They live in
their own repository, `matgraph`, which this repo includes as the git submodule **`vendor/matgraph`**
(pinned to an exact commit). The reason: a second project (another author's exercise generator) uses
and extends the same library, so there must be one source of truth that both can change.

- How the library grows, its strategy and QA depth: `vendor/matgraph/docs/library-growth.md`.
- How to add or change a component, version rules, review: `vendor/matgraph/CONTRIBUTING.md`.
- How the two projects stay in sync: `docs/library-sync.md` (this repo's workflow).

## What this repo still owns

| Thing | Where | Why it is here |
|---|---|---|
| The **demand queue** | `state/diagram-requests.json`, `scripts/diagram_requests.py` | An author subagent that needs a diagram nobody built stops and files a request here. |
| The registry-driven **content QA** | `src/mathpdf/qa/registry.py`, `scripts/qa_diagrams.py`, `make qa` | Compiles every registered component with this repo's full lint (house style, structure) and checks its golden render. |
| The **author rules** for diagrams | `.claude/skills/author-subtemat/SKILL.md` §4 | Registered components only; read `vendor/matgraph/registry.json` first. |

The library has its own, smaller gate (`make library-check`) that a library pull request must pass;
`make qa` here is the stricter second check on the pinned version.

## Closing a diagram request

1. A Develop session builds the component **in the library** (`cd vendor/matgraph`, branch, follow
   `CONTRIBUTING.md`, `make check`, pull request, merge, tag).
2. Take the new version in here (`docs/library-sync.md`): move the pin, run `make check` and `make qa`.
3. Only then close the request as `done` in `state/diagram-requests.json`. Validation requires the
   component id to exist in the **pinned** `vendor/matgraph/registry.json`, so a request cannot be
   closed against code the repo does not yet contain.
4. A request the human rejects is closed `rejected` with a reason, as before.
