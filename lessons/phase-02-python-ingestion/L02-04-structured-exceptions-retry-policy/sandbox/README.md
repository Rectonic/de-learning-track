# Sandbox — L02-04 Structured exceptions

## Файлы
- `templates/exceptions.py` — иерархия Retail360Error и потомки.
- `templates/retry_policy.py` — `RetryPolicy` dataclass.
- `templates/test_exceptions.py` — pytest для иерархии и policy.

## Запуск
```bash
pip install tenacity pytest
pytest templates/test_exceptions.py -v
```
