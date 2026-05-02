# Sandbox — L02-09 Schema drift detection

## Файлы
- `templates/expected_schema.json` — пример контракта.
- `templates/schema_diff.py` — `diff_schemas`, `assert_no_breaking`, `SchemaDriftError`.
- `templates/test_schema_diff.py` — кейсы для каждой категории drift.

## Запуск
```bash
pip install pytest
pytest templates/test_schema_diff.py -v
```
