.PHONY: init test clean

PROJECT := ../../../../retail-360-data-platform

init:
	mkdir -p $(PROJECT)/src/retail360 $(PROJECT)/tests
	cp templates/pyproject.toml $(PROJECT)/pyproject.toml
	cp templates/python-version $(PROJECT)/.python-version
	cp templates/src/retail360/__init__.py $(PROJECT)/src/retail360/__init__.py
	cp templates/tests/test_smoke.py $(PROJECT)/tests/test_smoke.py
	cp templates/tests/conftest.py $(PROJECT)/tests/conftest.py
	@echo "Now: cd $(PROJECT) && uv sync && uv run pytest"

test:
	cd $(PROJECT) && uv run pytest -v

clean:
	rm -rf $(PROJECT)/.venv $(PROJECT)/uv.lock $(PROJECT)/.pytest_cache
