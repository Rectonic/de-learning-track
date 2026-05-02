# Sandbox — L06-04

```bash
cp templates/idempotent_task.py orchestration/dags/
astro dev start
```

## Idempotency test

```bash
# UI: trigger idempotent_orders за 2026-04-28 → success → row count = 100
# Re-run (Clear → Trigger): row count всё ещё 100, не 200
```

Проверка из контейнера:

```bash
astro dev bash
duckdb -c "SELECT count(*) FROM read_parquet('include/bronze/orders/order_date=2026-04-28/*.parquet')"
# должно быть 100
```

## Failure injection

1. Открой `dags/idempotent_task.py`, добавь в `fetch` после первой строки: `import random; raise ConnectionError("transient")` под условием `if random.random() < 0.6`.
2. Trigger → видишь, что Airflow ретраит до 2 раз с exponential backoff. Eventually проходит.

## Acceptance

- [ ] Двойной запуск даёт идентичный partition (100 rows, не 200).
- [ ] `validate_schema` task не ретраится при `AirflowFailException`.
- [ ] Понимаешь что `existing_data_behavior="delete_matching"` делает атомарную замену партиции.
