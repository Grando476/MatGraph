# Golden documents

Whole subtemat documents the human accepted and chose as a pattern for an entire document
(structure, rhythm of theory / example / method box / exercise, use of diagrams). They are
separate from `golden_blocks/` and do **not** count toward its target of 8.

| Document | Source | Accepted |
|---|---|---|
| `zbiory/dzialania-na-przedzialach/` (`.tex` + `.answers.json`) | `build/zbiory/dzialania-na-przedzialach.tex`, revision 7, with the manual layout workarounds removed (see below) | 2026-10-08 |

## Lite edition

`lite/<temat>/<subtemat>/` holds golden documents of the **lite edition** (the very simplified
PDF, `docs/lite-version.md`). They are the pattern for authoring further lite documents and are
read **instead of** the full-edition goldens when the lite edition is authored.

| Document | Source | Accepted |
|---|---|---|
| `lite/potegi-o-wykladniku-calkowitym/definicja-potegi-o-wykladniku-naturalnym/` (`.tex` + `.answers.json`) | `build/.../lite/definicja-potegi-o-wykladniku-naturalnym.tex`, revision 8 | 2026-10-15 |

What this first one demonstrates: opens with the idea (power as a shortened product), one worked
example per section, every equation on its own display line, the intermediate step where minus
signs pair up, bracket versus no bracket compared directly, no separate "common mistake" section
(the human removed it), five short exercises, no diagram, 4 pages, no manual page breaks.
Add a lite golden only on the human's explicit yes, after the document is accepted.

Read as a style reference only; never copy content. A snapshot: later revisions of the build do
not update it. Replace it only on the human's explicit yes.

## No manual layout workarounds

The snapshot has no `\newpage` or `\nopagebreak`. The accepted build (rev 7) used them as patches
before `matgraph.cls` kept headings and lead-ins with their text (heading room 220pt). With the
current class the snapshot compiles with `qa_report` PASS and the same 10 pages, so those hacks
are not a pattern to copy: let the class place page breaks, and use `\mg@needspace` only when the
`page_breaks` gate or `/evaluate` reports a stranded line.
