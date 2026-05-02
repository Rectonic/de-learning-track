# External repos — L02-04

## Reference: exception design
1. **[python-attrs/cattrs](https://github.com/python-attrs/cattrs)** — посмотри как они структурируют ошибки сериализации (chained, with context).
2. **[pydantic/pydantic](https://github.com/pydantic/pydantic)** — `ValidationError` как образец structured error: содержит список `errors()` с location/type.
3. **[encode/httpx](https://github.com/encode/httpx)** — иерархия `HTTPError` → `RequestError` / `HTTPStatusError`. Почитай `_exceptions.py`.

## Retry libraries
4. **[jd/tenacity](https://github.com/jd/tenacity)** — официальные docs про `retry_if_exception_type`, `wait_chain`, `before_sleep`.
5. **[litl/backoff](https://github.com/litl/backoff)** — альтернативный API: `@backoff.on_exception(backoff.expo, TransientError, max_tries=5)`.

## Production examples
6. **[apache/airflow — exceptions.py](https://github.com/apache/airflow/blob/main/airflow/exceptions.py)** — посмотри иерархию: `AirflowException` → `AirflowSkipException`, `AirflowTaskTimeout`, etc.
7. **[stripe/stripe-python — error.py](https://github.com/stripe/stripe-python)** — `RateLimitError`, `APIConnectionError`, `InvalidRequestError` — образец публичной error API.

## Дополнительно
- [PEP 3134 — Exception Chaining](https://peps.python.org/pep-3134/) — почему `from e` важен.
- [Real Python — Python Exceptions](https://realpython.com/python-exceptions/) — основы.
