# Math typesetting & PDF quality standards

> Metadata: source = project design (2026-07-11). Seed standards; expand during requirements
> gathering. These feed the Tier 2 content-QA checks (`docs/testing-strategy.md`).

Working baseline for what a "good" educational math PDF looks like. Refine once requirements
are gathered.

## Typesetting

- Use LaTeX math mode for all mathematics — never Unicode-only math in body text.
- Prefer semantic environments (`equation`, `align`, `theorem`, `definition`, `example`) over
  manual spacing.
- No overfull/underfull box warnings above the configured threshold.
- Consistent notation within a document (one symbol = one meaning).

## Structure

- Every document compiles standalone with `pdflatex` (no missing packages).
- Sections/headings present and ordered; no leftover placeholder tokens.
- All `\label`/`\ref`/`\cite` resolve (no `??` in output).

## Page breaks

Prevention lives in `matgraph.cls` (§4.00); detection in Tier-2 QA (`src/mathpdf/qa/pagebreaks.py`,
the `page_breaks` check of `scripts/qa_report.py`); judgement in `/evaluate` (rubric dimension 4).

- **No widows or orphans:** a paragraph never leaves a single line alone at the top or bottom of a
  page (`\widowpenalty`/`\clubpenalty` = 10000).
- **Short boxes never split:** `definition`, `theorem`, `tip`, `method` and `plot` are unbreakable; if one does
  not fit, it moves to the next page whole.
- **Problems:** a problem up to half a page tall is never split. A longer one may split, preferably
  between the statement and the solution; the „ROZWIĄZANIE” header always stays with the first lines
  of the solution, and a problem does not start unless about 10 lines of it fit.
- **Headings** stay with the text that follows them: a section or subsection starts a new page unless
  220pt is left under its top (spacing, heading, a lead-in and the first box), and the class logs
  `MGHEAD kind=… page=… left=…pt moved=…`; QA fails a heading left stranded. A line that introduces a
  `plot` stays on the plot's page.
- **Lead-ins:** a line that ends a page with a colon ("... zapisujemy to tak:") is a lead-in left
  away from what it introduces; QA reads the rendered PDF (`pdftotext -bbox-layout`) and fails it.
  Fix: `\mg@needspace{...}` before the lead-in. A lead-in that ends in a full stop cannot be
  told from a legitimate last line, so that case stays with `/evaluate`.
- Every box that splits writes `MGBREAK env=… page=… first=…pt` to the log. QA **fails** a split
  short box or a first part under 60pt (title only), and lists every other split as info.
- Trade-off: moving a box whole can leave the bottom of a page partly empty. That is accepted; a
  page more than about half empty in the middle of a document is a presentation finding for the
  evaluator, not a gate failure.

## Pedagogical quality (rubric — see `state/evaluator-rubric.md`)

- **Correctness:** the mathematics is right (statements, steps, results).
- **Clarity:** explanations are understandable at the target level.
- **Difficulty:** matches the stated audience/grade.
- **Formatting:** clean layout, readable figures/tables, consistent style.

## To be defined during requirements gathering

Target audience & grade levels, languages, document types (worksheets, exams, lecture notes),
branding/templates, accessibility requirements, and concrete numeric thresholds for each check.

## Neobrutalist theme (2026-10-08)

The PDFs are shown inside a neobrutalist web app, so MatGraph mirrors its CSS tokens
(`--neo-*`, `--bg-*`, `--text-*`): cream `#fbf7ee` page (no dot grid), pure black text and
borders, white cards, hard offset shadows with no blur, and pop colours only as fills. Body and
headings are Plus Jakarta Sans (OFL, bundled in `vendor/matgraph/fonts/`); math stays
TeX Gyre Pagella Math.

| Element | Web token | MatGraph token / value |
|---|---|---|
| page | `--bg-main` | `mgColorPageBg` cream |
| border | `--border-dark`, `--neo-border-width` | black, `\mgBorderWidth` = 1.6pt |
| shadow | `--neo-shadow` 4px | `mg/shadow`, `\mgShadowOffset` = 4pt, black, opacity 1 |
| definition / theorem / tip | blue / yellow / green | `mgColorDefHeader` / `ThmHeader` / `TipHeader` |
| method / problem | purple / orange | `mgColorMethod` / `ProbHeader` |
| accent text (section number, strike) | pink | `mgColorAccent` (darker pink for contrast) |
| diagram curves | black + pink | `mgColorPlot1..3` (solid, dashed, dotted) |

A `plot` inside a `problem` is frameless (no border, no shadow, no card): the problem card already frames it.
A `plot` in the running text keeps the 1.6pt frame and the hard shadow.

Diagram goldens are regenerated after an intentional style change with
`scripts/regen_goldens.py`; look at every PNG before committing.

## The `method` box

A how-to recipe the student follows is written in the `method` environment, not as a bold „Metoda.”
paragraph: `\begin{method}[optional title] ... \end{method}`. It is a white card with a purple
METODA tag on its top edge (purple is used for nothing else, so it cannot be mistaken for the blue
definition, yellow theorem or green tip). An `enumerate` inside it gets round numbered step badges;
a method written as prose stays a plain paragraph inside the box. A `\subsection{Metoda: ...}`
heading is a different thing and stays a heading. Added 2026-10-06 at the human's request; documents
accepted before that keep their `\textbf{Metoda.}` paragraphs.

## Side remarks: `tip` is for hints only

`tip` (WSKAZÓWKA, green) holds a real hint or mnemonic that helps the student solve or remember (a rule of
thumb, keywords that signal a method, control questions). A typical mistake or a confusion is **not** a hint:
write it as ordinary text, right after the thing it warns about, with the numbers that show why it is wrong.
A plain fact or rule goes in the text, a `definition` or a `theorem`.

History: on 2026-10-06 a separate amber `warning` box (TYPOWY BŁĄD) was built for mistakes and tried in a real
document; the human did not like it and had it removed. Mistakes stay plain text. The accepted documents that
used `tip` for warnings are listed in `state/backlog.md`.
