# Backfill runbook — orders pipeline

## 1. Trigger

- Reason: _<source schema change / incident / restate request>_
- Requester: _<team/person>_
- Severity: _<P0 / P1 / P2>_
- Date: _<2026-04-28>_

## 2. Window

- Start: `2026-04-01 00:00 UTC`
- End:   `2026-04-30 23:59 UTC`
- TZ:    `UTC` (всегда явно!)
- DAG:   `idempotent_orders`
- Sources: `raw_oltp.orders`

## 3. Pre-flight checks

```sql
-- текущее состояние перед backfill
SELECT order_date, count(*), max(ingested_at)
FROM bronze.orders
WHERE order_date BETWEEN '2026-04-01' AND '2026-04-30'
GROUP BY order_date
ORDER BY order_date;
```

- [ ] Snapshot bronze.orders сделан (если destructive).
- [ ] Downstream consumers уведомлены (dbt CI, dashboards).
- [ ] Pool `api_partner` имеет ≥3 slots.
- [ ] Disk space на MinIO/S3 — место для перезаписи 30 партиций.

## 4. Steps

```bash
# 1. Pause downstream DAG'и (consumer_dbt_marts, consumer_quality_checks)
airflow dags pause consumer_dbt_marts
airflow dags pause consumer_quality_checks

# 2. Backfill batch 1: первые 15 дней
airflow dags backfill idempotent_orders \
  --start-date 2026-04-01 --end-date 2026-04-15 \
  --reset-dagruns

# 3. Validation gate (см. секцию 5) — должна пройти

# 4. Backfill batch 2: вторые 15 дней
airflow dags backfill idempotent_orders \
  --start-date 2026-04-16 --end-date 2026-04-30 \
  --reset-dagruns

# 5. Validation gate

# 6. Unpause downstream
airflow dags unpause consumer_dbt_marts
airflow dags unpause consumer_quality_checks
```

## 5. Validation

```sql
-- rowcount per day
SELECT order_date, count(*) AS rows
FROM bronze.orders
WHERE order_date BETWEEN '2026-04-01' AND '2026-04-30'
GROUP BY order_date
ORDER BY order_date;
-- Acceptance: каждый день имеет rows > 0, не более 5% deviation от source.

-- distinct order_id
SELECT count(*) - count(DISTINCT order_id) AS dupes
FROM bronze.orders
WHERE order_date BETWEEN '2026-04-01' AND '2026-04-30';
-- Acceptance: 0.

-- сверка с источником
SELECT date, count(*) FROM raw_oltp.orders
WHERE date BETWEEN '2026-04-01' AND '2026-04-30' GROUP BY date;
-- Acceptance: row count в bronze совпадает с source ±0.1%.
```

## 6. Rollback

Если validation провалилась:

```bash
# 1. Не паниковать, downstream paused → даунстрим не загрязнён.
# 2. Восстановить из snapshot:
mc cp -r minio/snapshots/bronze_orders_20260428/ minio/bronze/orders/
# или для DB: pg_restore из dump.

# 3. Investigation: проверить какие партиции имеют проблему (валидационные SQL выше).
# 4. Fix root cause, перезапуск backfill только сломанных дат.
```

## 7. Resume

Если процесс упал в середине:

```bash
# Проверить, на какой дате упал
airflow dags list-runs -d idempotent_orders --state failed | head

# Продолжить с этой даты
airflow dags backfill idempotent_orders \
  --start-date <failed_date> --end-date 2026-04-30 \
  --reset-dagruns
```

## 8. Post-mortem

После завершения:
- [ ] Rowcounts задокументированы.
- [ ] Время выполнения ___ часов (для будущей оценки).
- [ ] Что сломалось / что улучшить — занести в `docs/postmortems/`.
