SHELL := /bin/bash
.DEFAULT_GOAL := help

# === Variables ===
PYTHON ?= uv run python
PYTEST ?= uv run pytest
RUFF   ?= uv run ruff

# === Targets ===

.PHONY: help
help:  ## Print this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

.PHONY: install
install:  ## Install Python deps with uv
	uv sync --extra dev

.PHONY: up
up:  ## Start local stack (postgres + minio)
	docker compose up -d
	@echo "Stack is up. Run 'make seed' next."

.PHONY: down
down:  ## Stop stack, keep volumes
	docker compose down

.PHONY: clean
clean:  ## Stop stack AND wipe volumes
	docker compose down -v
	rm -rf .pytest_cache .ruff_cache **/__pycache__

.PHONY: seed
seed:  ## Load sample data into local stack
	$(PYTHON) -m retail360 seed --rows 1000

.PHONY: run
run:  ## Run main CLI workflow
	$(PYTHON) -m retail360 run

.PHONY: test
test:  ## Run pytest
	$(PYTEST) -v

.PHONY: lint
lint:  ## Run ruff lint
	$(RUFF) check src tests

.PHONY: fmt
fmt:  ## Auto-format code
	$(RUFF) format src tests
	$(RUFF) check --fix src tests

.PHONY: ci
ci: lint test  ## Lint + test (used by GitHub Actions)
