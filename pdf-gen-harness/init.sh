#!/usr/bin/env bash
# init.sh — one-time initialization phase for the mathpdf harness.
# Produces a runnable, verified environment. NO business/pipeline feature code here.
# (See docs/loop-engineering.md and the initialization-phase concept.)
set -euo pipefail

cd "$(dirname "$0")"

step() { printf '\n\033[1;34m==> %s\033[0m\n' "$1"; }
ok()   { printf '\033[1;32m    ok: %s\033[0m\n' "$1"; }
fail() { printf '\033[1;31m    FAIL: %s\033[0m\n' "$1" >&2; exit 1; }

step "Fetching the MatGraph library (git submodule vendor/matgraph)"
if [ ! -f vendor/matgraph/matgraph.cls ]; then
  git submodule update --init vendor/matgraph || fail "could not fetch vendor/matgraph (see docs/library-sync.md)"
fi
ok "MatGraph $(cat vendor/matgraph/VERSION) at $(git -C vendor/matgraph rev-parse --short HEAD)"

step "Checking prerequisites"
command -v python3  >/dev/null || fail "python3 not found"
command -v pdflatex >/dev/null || fail "pdflatex not found (install a LaTeX toolchain, e.g. texlive)"
command -v lualatex >/dev/null || fail "lualatex not found (the pipeline engine — MatGraph requires it)"
ok "python3: $(python3 --version 2>&1)"
ok "pdflatex + lualatex present"
if command -v pdftoppm >/dev/null; then
  ok "pdftoppm present (golden-render guard active)"
else
  printf '\033[1;33m    warn: pdftoppm not found — golden-render checks will be SKIPPED (install poppler-utils)\033[0m\n'
fi

step "Creating virtual environment (.venv)"
if [ ! -d .venv ]; then
  python3 -m venv .venv
  ok "created .venv"
else
  ok ".venv already exists"
fi
# shellcheck disable=SC1091
source .venv/bin/activate

step "Installing project + dev dependencies"
python -m pip install --quiet --upgrade pip
python -m pip install --quiet -e '.[dev]'
ok "dependencies installed"

step "Smoke render: sample LaTeX -> PDF"
mkdir -p build
if pdflatex -interaction=nonstopmode -halt-on-error -output-directory build samples/sample.tex >build/smoke.log 2>&1; then
  [ -f build/sample.pdf ] || fail "pdflatex reported success but build/sample.pdf is missing"
  cp -f build/sample.pdf build/smoke.pdf
  ok "rendered build/smoke.pdf"
else
  fail "sample LaTeX did not compile (see build/smoke.log)"
fi

step "Running Tier 1 engineering tests"
python -m pytest tests/engineering -m engineering -q || fail "engineering tests failed"
ok "engineering tests passed"

step "Running Tier 2 content QA (full gate, same as 'make qa')"
python scripts/qa_report.py samples/sample.tex || fail "content QA failed"
python scripts/qa_diagrams.py || fail "diagram-registry QA failed"
python scripts/verify_answers.py samples/answers || fail "answer verification failed"
python -m pytest tests/content -m content -q || fail "content tests failed"
ok "content QA passed"

step "Initialization complete"
cat <<'EOF'
    Environment is ready. Next:
      - Read STARTUP_CHECKLIST.md and state/PROGRESS.md
      - Verify anytime with:  make check   (Tier 1)  and  make qa  (Tier 2)
EOF
