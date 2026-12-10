# mathpdf harness — Makefile
# Two verification tiers (see docs/testing-strategy.md):
#   Tier 1 "check"  -> engineering tests of the Python machinery
#   Tier 2 "qa"     -> content QA of generated LaTeX/PDF artifacts

# Use the project venv if present, otherwise fall back to system python3.
PY := $(shell [ -x .venv/bin/python ] && echo .venv/bin/python || echo python3)

.DEFAULT_GOAL := help
.PHONY: help setup library lint typecheck test verify check qa render progress golden kit library-check library-goldens all clean

help: ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS=":.*?## "}; {printf "  \033[36m%-10s\033[0m %s\n", $$1, $$2}'

setup: ## One-time bootstrap (delegates to init.sh)
	./init.sh

# ---- Tier 1: engineering ---------------------------------------------------
lint: ## Tier 1: ruff lint
	$(PY) -m ruff check src scripts tests

typecheck: ## Tier 1: mypy type check
	$(PY) -m mypy

test: ## Tier 1: engineering unit tests
	$(PY) -m pytest tests/engineering -m engineering

verify: ## Tier 1: run engineering-tier features from feature_list.json
	$(PY) scripts/verify.py

check: library lint typecheck test verify ## Tier 1: full engineering gate

# ---- Tier 2: content QA ----------------------------------------------------
render: ## Render the sample LaTeX artifact to build/
	@mkdir -p build
	pdflatex -interaction=nonstopmode -halt-on-error -output-directory build samples/sample.tex >/dev/null
	@echo "Rendered build/sample.pdf"

qa: library ## Tier 2: content-QA gate over generated LaTeX/PDF artifacts
	$(PY) scripts/qa_report.py samples/sample.tex
	$(PY) scripts/qa_diagrams.py
	$(PY) scripts/verify_answers.py samples/answers
	$(PY) -m pytest tests/content -m content

# ---- MatGraph library (git submodule vendor/matgraph, docs/library-sync.md) ----
library: ## Fail with a clear message if the MatGraph submodule is not fetched
	@[ -f vendor/matgraph/matgraph.cls ] || { echo "MatGraph library missing: run  git submodule update --init"; exit 1; }

kit: library ## Build the shareable MatGraph kit (vendor/matgraph/dist/*.zip)
	$(MAKE) -C vendor/matgraph kit

library-check: library ## Run the library's own gate (what a library PR must pass)
	$(MAKE) -C vendor/matgraph check

library-goldens: library ## Re-mint the library's golden renders after an intended look change
	$(MAKE) -C vendor/matgraph goldens

# ---- Reporting -------------------------------------------------------------
progress: ## Report per-subtemat content progress (authored / evaluated pass|fail / to do)
	$(PY) scripts/subtemat_register.py

golden: ## Block-preference loop: golden blocks / target, rounds per block
	$(PY) scripts/compare_blocks.py status

# ---- Combined --------------------------------------------------------------
all: check qa ## Run both tiers

clean: ## Remove build artifacts
	rm -rf build
