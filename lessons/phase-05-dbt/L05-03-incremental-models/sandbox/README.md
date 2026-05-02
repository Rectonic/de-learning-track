# Sandbox — L05-03 Incremental models

## Файлы
- `templates/fct_orders_incremental.sql`

## Run
```bash
cp templates/fct_orders_incremental.sql models/marts/core/fct_orders.sql
dbt run --select fct_orders         # full build (table empty)
# Add new bronze rows
dbt run --select fct_orders         # incremental (delta only)
dbt run --select fct_orders --full-refresh  # rebuild
```

## Verify incremental
Check `target/run/.../fct_orders.sql` — увидишь `MERGE` statement only после first run.
