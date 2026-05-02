# Sandbox — L05-06 Custom tests

## Файлы
- `templates/refunds_le_orders.sql` — singular.
- `templates/no_future_dates.sql` — generic.
- `templates/_models_with_custom.yml` — schema using custom tests.

## Run
```bash
mkdir -p tests/generic
cp templates/refunds_le_orders.sql tests/
cp templates/no_future_dates.sql tests/generic/
cp templates/_models_with_custom.yml models/marts/core/

dbt test --select fct_orders --store-failures
```

## Inspect failures
```sql
SELECT * FROM dbt_test__failures.no_future_dates_fct_orders_order_date;
```
