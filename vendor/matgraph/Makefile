# MatGraph library: class + diagram package + registry. Run `make help`.
PY := python3
.DEFAULT_GOAL := help
.PHONY: help check fast goldens kit

help: ## Show targets
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS=":.*?## "}; {printf "  %-9s %s\n", $$1, $$2}'

check: ## Full gate: registry, renders vs goldens, kit (needs lualatex + pdftoppm)
	$(PY) tools/check.py

fast: ## Registry/version checks only (no TeX needed)
	$(PY) tools/check.py --fast

goldens: ## Re-mint golden PNGs after an intentional style change (then LOOK at them)
	$(PY) tools/regen_goldens.py

kit: ## Build dist/matgraph-kit/ and dist/matgraph-kit-<version>.zip for people who only use the library
	$(PY) tools/build_kit.py --zip
