# Backfill runbook — orders

## Trigger
- Bug XXX-NNN: ...

## Window
- From: YYYY-MM-DD
- To: YYYY-MM-DD (exclusive)

## Pre-flight
- [ ] Pause downstream Airflow DAGs.
- [ ] S3 versioning enabled.
- [ ] Snapshot critical partitions to `archive/`.

## Steps
1. `python backfill.py run --from <> --to <> --dry-run` — verify scope.
2. `python backfill.py run --from <> --to <>` — execute.
3. Validate manifest in `bronze/orders/order_date=*/`.
4. `dbt run --select stg_orders+`.
5. Run validation queries (см. ниже).

## Validation
```sql
SELECT order_date, COUNT(*), SUM(amount_cents)
FROM read_parquet('bronze/orders/**/*.parquet', hive_partitioning=true)
WHERE order_date BETWEEN '<from>' AND '<to>'
GROUP BY order_date ORDER BY order_date;
```
- Row count в expected range.
- Sum матчит upstream (если known).

## Rollback
- Если new data wrong: `aws s3 sync archive/<run> s3://bronze/orders/`.

## Resume
- Resume Airflow DAGs.
- Update incident ticket.
