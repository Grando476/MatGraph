#!/usr/bin/env bash
# Compile a MatGraph document: ./build.sh path/to/file.tex   (writes the PDF next to it)
# The class, the diagram package and the fonts are found through TEXINPUTS, so the .tex file can
# live anywhere (this folder, examples/, or your own project).
set -euo pipefail
[ $# -eq 1 ] || { echo "usage: $0 file.tex" >&2; exit 2; }
command -v lualatex >/dev/null || { echo "lualatex not found: install TeX Live (texlive-luatex)" >&2; exit 1; }
KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
cd "$(dirname "$SRC")"
TEXINPUTS="$KIT//:" lualatex -interaction=nonstopmode -halt-on-error "$(basename "$SRC")" >/dev/null \
  || { echo "compile failed, see $(basename "${SRC%.tex}").log" >&2; exit 1; }
echo "OK: ${SRC%.tex}.pdf"
