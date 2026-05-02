# External repos — L02-03

## HTTP clients

1. **[encode/httpx](https://github.com/encode/httpx)** — modern HTTP client, sync + async, лучшая типизация. **Рекомендованный default.**
2. **[psf/requests](https://github.com/psf/requests)** — battle-tested, проверенный, sync.
3. **[lundberg/respx](https://github.com/lundberg/respx)** — mock для httpx. Используй в pytest.

## Retry libraries

4. **[jd/tenacity](https://github.com/jd/tenacity)** — retry decorator, гибкий, хорошо документирован.
5. **[litl/backoff](https://github.com/litl/backoff)** — альтернатива tenacity, simpler API.

## Production examples

6. **[apache/airflow — providers/http](https://github.com/apache/airflow/tree/main/airflow/providers/http)** — production-grade HTTP hooks/operators в Airflow.
7. **[stripe/stripe-python](https://github.com/stripe/stripe-python)** — пример production SDK с правильным retry, rate-limit, idempotency-key handling.

## Дополнительное чтение

- [httpx docs — Timeouts](https://www.python-httpx.org/advanced/#timeout-configuration).
- [GitHub blog — exponential backoff](https://github.blog/2022-03-31-the-anatomy-of-cls/).
