# Sandbox — L02-05 Tests

## Файлы
- `templates/conftest.py` — общие фикстуры.
- `templates/test_examples.py` — tmp_path, monkeypatch, parametrize, caplog, markers.
- `templates/pyproject_snippet.toml` — конфиг markers и addopts.

## Запуск
```bash
pip install pytest pytest-cov

# Default — без slow/integration
pytest -v

# Все маркированные
pytest -v -m slow
pytest -v -m integration

# Все вообще
pytest -v -m ''
```
