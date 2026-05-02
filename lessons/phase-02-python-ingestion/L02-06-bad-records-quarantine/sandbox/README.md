# Sandbox — L02-06 Bad records и quarantine

## Файлы
- `templates/schemas.py` — pydantic v2 модели Order/Customer.
- `templates/validate.py` — `validate_rows`, `write_validation_artifacts`, `check_threshold`.
- `templates/test_validate.py` — pytest все good / mix / threshold.

## Запуск
```bash
pip install pydantic pytest
pytest templates/test_validate.py -v
```
