# Guide for AI agents using the MatGraph kit

You write LaTeX documents (exercises with diagrams) in a fixed house style. Follow these rules exactly.

## Hard rules

1. **Engine is LuaLaTeX.** Compile with `./build.sh file.tex` (from the kit folder) and read the exit code.
   Never claim a document works without compiling it.
2. **Document class:** `\documentclass{matgraph}`. Do not load the diagram package yourself.
3. **Diagrams: registered components only.** The full list, with exact signatures, is `DIAGRAMS.md`
   (machine-readable: `registry.json`, keys `components[].signature`). Call a component exactly by
   its signature. Never write raw TikZ/pgfplots, never invent a command.
4. **Every diagram sits in a `plot` card:** `\begin{plot}[{caption}] ... \end{plot}`. Numbers and
   explanation go in the caption, not in the picture (house style is minimal: shape + marked points).
5. **No raw colours, widths or fonts.** Do not use `\color`, `\textcolor`, `xcolor` names or hex
   values. Style comes from the class.
6. **The diagram must be mathematically true.** If you mark a root at 3, the curve must cross zero at
   3. The kit does not verify this; you do. Recompute every marked value before you finish.
7. **Exercises:** `problem` containing the statement, its `plot` if any, and a nested `solution`.
8. **If nothing fits, stop and say so** (what the diagram must show plus a concrete example). Do not
   improvise a drawing.

## Workflow

1. Pick the component in `DIAGRAMS.md` by the "Use it for" line.
2. Copy its snippet, change the numbers, keep every command's argument count.
3. `./build.sh yourfile.tex`. On failure read `yourfile.log` (first `!` line), fix, rebuild.
4. Convert the PDF to an image and look at it (e.g. `pdftoppm -r 100 -png yourfile.pdf page`):
   labels must not overlap, marked points must sit where the maths says.

## Frequent mistakes

- Wrong number of `{}` arguments for a command: compare with the signature table.
- Coordinates outside the axis range given to the environment: keep them inside `[min, max]`.
- In `mgparabola` curves write `\x*\x` for x squared, not `\x^2`.
- Writing the end type wrongly: interval ends are exactly `closed`, `open` or `inf` (anything else draws closed).
- Compiling with `pdflatex`: the class stops with an engine error. Use LuaLaTeX.
