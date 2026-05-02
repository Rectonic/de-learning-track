# Sandbox — L02-08 CLI с typer

## Файлы
- `templates/cli.py` — typer app с `ingest`, `transform`, `version`.
- `templates/test_cli.py` — CliRunner тесты.

## Запуск
```bash
pip install typer pytest

# CLI вживую
python templates/cli.py --help
python templates/cli.py ingest orders --since=2026-04-28T00:00:00 --dry-run
python templates/cli.py transform run fct_orders -v

# Tests
pytest templates/test_cli.py -v
```
