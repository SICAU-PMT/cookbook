.PHONY: help install format format-check lint check fix test test-notebooks \
        audit-notebook verify-registry sort-authors validate-notebooks setup-fonts \
        web-install web-dev web-build web-preview clean

help:
	@echo "SICAU-PMT Cookbook Commands:"
	@echo ""
	@echo "  Python & Validation:"
	@echo "    make install             - Sync Python dependencies with uv"
	@echo "    make check               - Run ruff format check + lint + registry & notebook checks"
	@echo "    make fix                 - Auto-fix Python & notebook formatting with ruff"
	@echo "    make verify-registry     - Validate authors.yaml & registry.yaml schemas, paths, URLs"
	@echo "    make sort-authors        - Sort authors.yaml alphabetically (case-insensitive)"
	@echo "    make validate-notebooks  - Validate notebook structure & cells"
	@echo "    make audit-notebook NOTEBOOK=<path> - Audit a single notebook with cookbook-audit"
	@echo "    make test                - Run pytest suite"
	@echo "    make test-notebooks [NOTEBOOK=<path>] - Run notebook pytest checks"
	@echo ""
	@echo "  Frontend & Fonts:"
	@echo "    make setup-fonts         - Build unicode-range WOFF2 slices for PMT Serif CJK"
	@echo "    make web-install         - Install frontend npm dependencies"
	@echo "    make web-dev             - Start local Astro dev server"
	@echo "    make web-build           - Build static site to web/dist"
	@echo "    make web-preview         - Preview built static site"

install:
	uv sync --dev

format:
	uv run ruff format .

format-check:
	uv run ruff format --check .

lint:
	uv run ruff check .

fix:
	uv run ruff check --fix .
	uv run ruff format .

sort-authors:
	uv run python scripts/validate_authors_sorted.py --fix

verify-registry:
	uv run python .github/scripts/verify_registry.py

validate-notebooks:
	@notebooks=$$(find . -name "*.ipynb" -not -path "*/.*" -not -path "*/node_modules/*"); \
	if [ -z "$$notebooks" ]; then \
		echo "No notebooks found yet; skipping notebook validation."; \
	else \
		uv run python scripts/validate_notebooks.py $$notebooks; \
	fi

audit-notebook:
	@if [ -z "$(NOTEBOOK)" ]; then \
		echo "Usage: make audit-notebook NOTEBOOK=notebooks/path/to/guide.ipynb"; \
		exit 1; \
	fi
	uv run python .agent/skills/cookbook-audit/validate_notebook.py "$(NOTEBOOK)"

check: format-check lint
	uv run python scripts/validate_authors_sorted.py
	uv run python .github/scripts/verify_registry.py schema
	uv run python .github/scripts/verify_registry.py registry
	uv run python .github/scripts/verify_registry.py paths
	@$(MAKE) validate-notebooks

test:
	uv run pytest -v

test-notebooks:
	@if [ -n "$(NOTEBOOK)" ]; then \
		uv run pytest tests/notebook_tests/test_notebooks.py -v --notebook "$(NOTEBOOK)"; \
	else \
		uv run pytest tests/notebook_tests/test_notebooks.py -v; \
	fi

setup-fonts:
	uv run python scripts/setup_fonts.py

web-install:
	cd web && npm install

web-dev:
	cd web && npm run dev

web-build:
	cd web && npm run build

web-preview:
	cd web && npm run preview

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	rm -rf web/dist web/.astro .agent/skills/cookbook-audit/tmp
