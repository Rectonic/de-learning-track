# Sandbox — L05-02 dbt tests/docs/freshness

## Файлы
- `templates/_models.yml` — schema with tests + freshness.
- `templates/docs.md` — re-usable doc blocks.

## Run
```bash
cp templates/_models.yml ./models/staging/
cp templates/docs.md ./models/staging/
dbt test
dbt source freshness
dbt docs generate && dbt docs serve
```

## Break a test
```sql
INSERT INTO bronze.orders SELECT * FROM bronze.orders LIMIT 1;
dbt test --select stg_orders --store-failures
SELECT * FROM dbt_test__failures.unique_stg_orders_order_id;
```
