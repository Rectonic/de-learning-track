# External repos — L02-05

## Pytest ecosystem
1. **[pytest-dev/pytest](https://github.com/pytest-dev/pytest)** — официальная документация, особенно про fixtures.
2. **[pytest-dev/pytest-mock](https://github.com/pytest-dev/pytest-mock)** — `mocker` fixture поверх unittest.mock.
3. **[lundberg/respx](https://github.com/lundberg/respx)** — mock httpx (unit-уровень).
4. **[kevin1024/vcrpy](https://github.com/kevin1024/vcrpy)** — record/replay HTTP cassettes (integration).
5. **[pytest-dev/pytest-cov](https://github.com/pytest-dev/pytest-cov)** — coverage report.

## Testcontainers
6. **[testcontainers/testcontainers-python](https://github.com/testcontainers/testcontainers-python)** — Postgres/Kafka/Localstack из pytest fixture.

## Production patterns
7. **[apache/airflow — tests/](https://github.com/apache/airflow/tree/main/tests)** — большой scale, разделение unit/integration/system, conftest.py-структура.
8. **[dbt-labs/dbt-core — tests/](https://github.com/dbt-labs/dbt-core/tree/main/tests)** — образец фикстур для тестирования compiler-а.

## Дополнительно
- [Real Python — pytest](https://realpython.com/pytest-python-testing/) — введение.
- [Brian Okken — pytest book](https://pythontest.com/pytest-book/) — углублённо.
