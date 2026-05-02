# Sandbox — L02-03 API client

## Файлы
- `templates/api_client.py` — Client с timeout, session, retry decorator.
- `templates/pagination.py` — generator paginator.
- `templates/test_api_client.py` — pytest с respx.

## Запуск
```bash
pip install httpx tenacity respx pytest
pytest templates/test_api_client.py -v
```
