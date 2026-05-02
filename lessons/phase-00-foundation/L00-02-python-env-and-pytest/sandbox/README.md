# Sandbox — L00-02

## Что внутри

- `Makefile` — `init`, `test`, `clean`.
- `templates/pyproject.toml` — стартовый манифест.
- `templates/src/retail360/__init__.py`.
- `templates/tests/test_smoke.py`.
- `templates/tests/conftest.py`.
- `templates/.python-version`.
- `exercises/01-add-second-test.md`, `02-add-extras.md`.

## Как запустить

```bash
cd sandbox
make init   # копирует шаблоны в retail-360-data-platform/
cd ../../../../retail-360-data-platform
uv sync
uv run pytest
```

Для альтернативы без `uv`: `python -m venv .venv && source .venv/bin/activate && pip install -e ".[dev]" && pytest`.
