# Sandbox — L02-01

## Файлы
- `templates/utils/logging_setup.py` — dictConfig.
- `templates/utils/paths.py` — Path-helpers для data layout.
- `templates/config.py` — Settings dataclass.
- `templates/example_pipeline.py` — пример использования всего.
- `templates/test_logging.py` — pytest для проверки.

## Запуск
```bash
python -m venv .venv && source .venv/bin/activate
pip install -e .
RETAIL360_API_KEY=fake python templates/example_pipeline.py
pytest templates/test_logging.py
mypy templates/ --strict
```
