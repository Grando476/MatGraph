# Library growth: how components are added and kept honest

> Governs how MatGraph's visual vocabulary grows from a handful of primitives into a maintained
> library, and how tooling and QA stay in contract with it. Originally written in the `mathpdf`
> harness (2026-07-11); the library is now its own repository, so paths below are library-relative.
> To add or change a component, follow `CONTRIBUTING.md`.

## The problem

`matgraph.cls` is **not** in its final state. Its *identity layer* (fonts, color tokens, box
environments — Blocks 1–4, 7–9) is largely complete and **stable**. Its *component layer*
(shapes, graphs, geometry — Blocks 5, 6, 6b) is barely started and will **grow continuously** as
new subtematy demand new diagram types. Those two layers change at very different rates, so they
must be managed differently. This doc is about the component layer.

### What exists today is styling, not components

Blocks 5/6/6b currently provide **named styles + vocabulary**, not parameterized shapes:

- **Block 5** — pgfplots styles (`mg/axis`, `mg/plot1..3`, `mg/point`). You still hand-write the
  `axis` + `\addplot`.
- **Block 6** — geometry styles (`mg/geoline`, `mg/geodash`, `mg/geofill`, `mg/geopoint`,
  `mg/geolabel`) plus one real component macro, `\mgrightangle`.
- **Block 6b** — number-line styles + track heights (`\mgTrackA/B/R`, `mg/numline`,
  `mg/interval1/2/R`) — ingredients, not a "draw interval [a,b]" component.

So growth happens at the **component layer** built *on top of* these stable styles.

## Strategy: seed the core, gate an escape hatch, harvest the tail (approved)

Neither pure "library-first" nor pure "invent-then-harvest". The balance tips toward
library-first for the core **because matura math has a finite, enumerable set of diagram
archetypes** — the coverage-gap risk that normally sinks library-first is small here.

1. **Seed a small core library** of the high-frequency archetypes, built on the existing styles,
   **on demand** (don't build all speculatively). The number-line proves the pattern. Candidate
   core set: number line w/ interval(s), coordinate plane with points, linear function, parabola
   with vertex/roots, unit circle / angle, right triangle with labeled sides, generic polygon,
   simple stats (box-plot / histogram).
2. **Constrained escape hatch** for the long tail: the generator MAY emit free-form
   TikZ/pgfplots, but **only using named `mg/*` styles** (never raw colors/widths), and it MUST
   **tag** the block as unvetted so QA applies the stricter freeform gate.
3. **Harvest**: when the escape hatch produces the same shape ~N times, **promote** it to a named
   component (with test + golden render). The library grows from evidence of real demand, not
   speculation. This is also where the user's "class is mostly right — fix imperfect bits as we
   hit them" note gets operationalized.

Why not pure invent-later: arbitrary TikZ is the hardest thing to QA — it can compile yet be
geometrically wrong, drift off style, and cost more tokens. Why not pure library-first: we don't
yet know the right parameterizations, and each component is real work to build + verify — so
build on demand.

## Maintenance plan (five pieces)

1. **Split by rate-of-change.** `matgraph.cls` stays the **stable identity contract** (Blocks
   1–4, 7–9). The growing diagram layer (Blocks 5, 6, 6b + future components) moves into a
   loaded **`matgraph-diagrams.sty`** so the `.cls` stops ballooning and the library versions
   independently. *(Refactor is behavior-preserving; gate on an unchanged reference render.)*
2. **Machine-readable component registry** — `registry.json`. Per component: name,
   signature/params, which subtemat/skill types use it, a minimal reference snippet, and its QA
   check. This one file is the pivot: the **generator prompt is built from it** (the agent only
   ever picks components that exist) and **Tier-2 QA validates against it**. It is the
   generator↔QA contract, specialized to diagrams.
3. **Every component enters with a test + a golden render.** No shape joins the library without
   (a) a compile smoke test and (b) a reference sample and golden PNG in `samples/diagrams/`. Growth stays green by
   construction — same discipline as `feature_list.json`.
4. **Demand arrives as an explicit request, never as freehand drawing.** A consumer (a person, or an
   AI agent writing a document) that needs a shape the registry lacks must stop and say what the
   diagram must show, with a concrete example and suggested parameters, rather than improvise raw
   TikZ. Requests are tracked by the consumer: the `mathpdf` harness keeps a validated queue
   (`state/diagram-requests.json`); other consumers may use issues. Whoever builds the component
   closes the request by pointing at the registry id. The original escape-hatch idea (tagged
   freeform blocks under a stricter QA gate) stays the fallback if drawing ever becomes autonomous.
5. **Staged QA depth.** v1 diagram QA = *compiles + style-compliant + structurally present*.
   Visual/geometric correctness (does the marked point actually lie on the curve?) is a **later
   tier** — flag it, don't block v1 on it. The maker never grades its own diagram (Tier-2
   independence still applies).

## Where this fits

This is the first and hardest instance of the already-planned **generator↔QA contract** step.
Sequence:

- **(a) — done (2026-07-11).** Split `.cls` → `.sty` behind a byte-identical reference render.
- **(b) — done (2026-07-11).** Defined `registry.json` and seeded the first
  component, `number-line` (`mgnumberline` env + `\mgintervalA/B/R`), with a compiling reference
  sample (`samples/diagrams/number_line.tex`) and a golden render (`.png` + sha256 in the
  registry).
- **(c) — done (2026-07-11).** Built the lualatex Tier-2 QA path (feature F06): engine
  auto-selected per document (`src/mathpdf/qa/compile.py`), house-style compliance
  (`qa/style.py`), and the golden-render guard (`qa/golden.py`), driven registry-wide by
  `scripts/qa_diagrams.py` (`qa/registry.py`) and wired into `make qa`.
- **(d) — ongoing.** Grow the core library on demand (parabola done 2026-07-11; coordinate
  plane, right triangle, … as needed), driven by consumer requests (piece 4).
