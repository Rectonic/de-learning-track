# Sandbox — L05-04 Snapshots

## Файлы
- `templates/customers_snapshot.sql` — SCD2 snapshot.
- `templates/dim_customers_pit.sql` — point-in-time view.

## Run
```bash
cp templates/customers_snapshot.sql snapshots/
dbt snapshot                      # first build
# UPDATE bronze.customers SET email='new@x.com' WHERE customer_id='C001';
dbt snapshot                      # second build — see expired + new
```

## Verify
```sql
SELECT customer_id, email, dbt_valid_from, dbt_valid_to
FROM snapshots.customers_snapshot
WHERE customer_id = 'C001'
ORDER BY dbt_valid_from;
```
