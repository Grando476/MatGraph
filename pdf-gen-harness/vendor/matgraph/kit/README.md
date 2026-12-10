# MatGraph kit

LaTeX class + diagram library used for the Polish matura mathematics PDFs. Self-contained: copy this
folder anywhere. Every diagram has a registered, documented command set, so you (or an AI agent)
can draw it by filling in numbers, not by writing TikZ.

| File | What it is |
|---|---|
| `DIAGRAMS.md` | **The reference**: every diagram, when to use it, every command, a working snippet and its picture |
| `AGENT_GUIDE.md` | Rules for AI agents that write documents with this kit (read it first if you are one) |
| `starter.tex` | A complete two-exercise document to copy |
| `examples/` | One working `.tex` + `.png` per diagram |
| `registry.json` | The same reference as `DIAGRAMS.md`, machine-readable |
| `matgraph.cls`, `matgraph-diagrams.sty`, `fonts/` | The class, the diagram package, bundled fonts |
| `build.sh`, `VERSION`, `CHANGELOG.md` | Compile helper, library version and its history |

## Quickstart

Requirements: **LuaLaTeX** with TikZ, pgfplots, tcolorbox, fontspec, unicode-math and polyglossia
(on Debian/Ubuntu: `texlive-luatex texlive-latex-extra texlive-pictures texlive-science texlive-lang-polish
texlive-fonts-extra`; a full TeX Live also works).

```bash
./build.sh starter.tex     # -> starter.pdf
```

Your own file starts with `\documentclass{matgraph}`. Compile it with `./build.sh path/to/file.tex`,
or add the kit to the search path yourself: `TEXINPUTS=/path/to/matgraph-kit//: lualatex file.tex`.
The diagram package loads automatically with the class (it cannot be loaded alone).

## Document building blocks

| Environment | Use |
|---|---|
| `\begin{problem}[Level] ... \end{problem}` | A framed exercise (header „ZADANIE” + level label). Never splits if short. |
| `\begin{solution} ... \end{solution}` | The worked solution, **inside** its `problem`. |
| `\begin{plot}[{caption}] ... \end{plot}` | The card every diagram goes in. Caption (optional) carries the numbers. |
| `\begin{definition}[Title]`, `theorem`, `tip`, `method` | Teaching boxes (definition, theorem, hint, numbered-steps method). |
| `\section{...}` | Section heading. Keep headings short. |

Conventions: Polish text, `$...$` maths, no em dashes, put displayed equations on their own line
(`\[ ... \]`), colours only through the class (never `\textcolor{red}`).

## Using a diagram

1. Open `DIAGRAMS.md`, find the diagram that matches the picture you need.
2. Copy its snippet into a `plot` card and change the numbers.
3. Build and look at the PDF. The picture and the maths must agree (a root you mark must be on the
   curve): the kit draws what you tell it, it does not check your mathematics.

If no diagram fits, do not hand-draw TikZ with your own colours: ask for a new component.

## Keeping the kit current

This folder is generated from the MatGraph library (`make kit`; version in `VERSION`). Do not edit the generated files
here: it cannot sync back. To change the library, see CONTRIBUTING.md in the library repository.
