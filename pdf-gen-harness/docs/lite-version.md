# Lite edition: the very simplified PDF (design, 2026-10-15)

Human request (2026-10-15): every subtemat also gets a very, very simplified PDF with the absolute
minimum needed to understand it, without rigorous definitions and details.

## Decisions (human)

- **Unit:** one lite PDF per subtemat (33 of them), not one per temat.
- **Source:** written **from scratch, independently** of the full edition. The lite author gets the
  subtemat name, the temat context and the input scope hints, NOT the full document.
- **Content per section:** one sentence of intuition, one worked example, one or two short
  exercises with an answer. No formal definitions, special cases or proofs.

## Contract (built 2026-10-15)

- Output (human's choice): `build/<temat>/<subtemat>/lite/<subtemat>.{tex,pdf,answers.json,evaluation.md}`;
  the full edition moved to `build/<temat>/<subtemat>/detail/<subtemat>.*`. The artifact stem is
  `<temat>/<subtemat>/<edition>/<subtemat>` (`mathpdf.naming.stem_for(..., edition)`).
- Register: a separate entry per edition (stem differs), own revision, status, notes; `make
  progress` prints a lite summary. Compare-mode block lists stay keyed by `<temat>/<subtemat>`.
- Skills: `/author-subtemat` has a "Lite edition" section, `/author-loop` takes `--lite`
  (`scripts/author_loop.py --edition lite`), `/evaluate` + `state/evaluator-rubric.md` have a lite section (a reader with no background can follow it; nothing false; nothing the full
  edition needs but a beginner does not).
- Gates: unchanged (compile, structure, house style, SymPy answers). Page-length target: a short
  document (about 2 to 4 pages), checked as a warning, not a failure.

## Open

- Whether lite documents may use the golden blocks (probably not: they are full-edition style).
- Resolved 2026-10-15 (human): no "Wersja skrócona" in the title; the edition is told by the path.
