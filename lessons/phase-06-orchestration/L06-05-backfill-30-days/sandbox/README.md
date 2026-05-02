# Sandbox — L06-05

Используй DAG `idempotent_orders` из L06-04.

```bash
astro dev start
astro dev bash
airflow dags backfill idempotent_orders \
  --start-date 2026-04-01 --end-date 2026-04-30 --reset-dagruns
```

Проверка идемпотентности:

```bash
duckdb -c "
SELECT order_date, count(*)
FROM read_parquet('include/bronze/orders/order_date=*/*.parquet')
GROUP BY order_date ORDER BY order_date;
"
# 30 строк, по 100 rows каждая
```

Перезапуск backfill — counts остаются 100, не удваиваются.

## Acceptance

- [ ] 30 DAG-runs появились в UI.
- [ ] Re-backfill не удваивает rowcount.
- [ ] Заполненный `backfill-orders-runbook.md` сохранён в `docs/runbooks/`.
