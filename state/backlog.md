# Backlog: distant TODO (not scheduled)

> Things the human wants done someday, but not now. Nothing here blocks a session; do not start an item
> unless the human asks. Newest first. When an item is done or dropped, delete it and say so in
> `state/PROGRESS.md`.

- [2026-10-06] **Take the warnings out of WSKAZÓWKA boxes in the already-accepted documents.** About 11 of the 15
  `tip` boxes in the documents accepted before 2026-10-06 are really typical mistakes or confusions (e.g. „Typowe błędy”,
  „Odwrotność to nie liczba przeciwna”, `|a+b|` vs `|a|+|b|`). The rule now says a mistake is ordinary text, not a
  `tip` (a separate `warning` box was tried and dropped, see `docs/pdf-standards.md` § Side remarks). The human chose to
  leave the old documents for now. If it is ever taken up: turn only the `\begin{tip}` boxes that are warnings into plain
  paragraphs (keep real hints such as „Trzy słowa-klucze”), re-run evaluation for each changed document (an edit voids
  the accepted verdict) and ask the human to re-accept. Do it together with the `method` box migration below, so each
  document is re-evaluated once.
- [2026-10-06] **Migrate the already-accepted documents to the new `method` box.** The `method` environment
  (indigo card, METODA pill, numbered step badges; `docs/pdf-standards.md` § The `method` box) replaces the bold
  `\textbf{Metoda.}` paragraph in *new* documents only. The human explicitly does **not** want the existing PDFs
  redone now. If it is ever taken up: touch only the `\textbf{Metoda.}` paragraphs (leave `\subsection{Metoda: ...}`
  headings alone), re-run `/author-loop` evaluation for each changed document (an edit voids the accepted verdict),
  and ask the human to re-accept. The golden blocks in `golden_blocks/` are records, not documents; leave them.
