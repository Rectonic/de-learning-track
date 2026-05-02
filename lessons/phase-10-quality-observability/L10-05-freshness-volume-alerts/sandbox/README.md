# Sandbox — L10-05

## Setup

```bash
docker compose up -d  # если ещё нет — поднимет Postgres
psql -h localhost -U postgres -d retail360 -f templates/health.sql
```

## Test 1 — Freshness baseline

Залей синтетику с искусственным lag:
```sql
-- В sandbox/templates/seed.sql или вручную
INSERT INTO warehouse.fct_orders (order_id, event_time, ...)
SELECT 'ord-' || g, now() - INTERVAL '2 hour', ...
FROM generate_series(1, 1000) g;
```

Запусти:
```bash
psql -h localhost -U postgres -d retail360 -f templates/health.sql
# Должен показать fct_orders stale 120 min, severity P3 (>60 threshold, <120 = 2*threshold)
```

## Test 2 — Volume anomaly

Дропни 90% сегодняшних строк:
```sql
DELETE FROM warehouse.fct_orders
WHERE DATE(event_time) = CURRENT_DATE
  AND random() < 0.9;
```

```bash
psql -h localhost -U postgres -d retail360 -f templates/volume_anomaly.sql
# status = LOW_ANOMALY, severity = P1 или P2 в зависимости от drop
```

## Test 3 — Alert routing

```bash
export DB_DSN="postgresql://postgres@localhost:5432/retail360"
export SLACK_WEBHOOK_URL="https://hooks.slack.com/services/TEST/MOCK"  # mock
python templates/freshness_check.py
# Печатает grouped breaches; не падает на mock URL
```

## Test 4 — Alertmanager dry-run

Проверь синтаксис YAML:
```bash
docker run --rm -v $(pwd)/templates:/etc/alertmanager/ \
  prom/alertmanager:latest \
  amtool check-config /etc/alertmanager/alert_routing.yml
```

## Acceptance

- [ ] `health.sql` создаёт `data_quality.freshness_history` и пишет в неё.
- [ ] При искусственном lag — severity P0/P1/P2/P3 рассчитывается корректно.
- [ ] `volume_anomaly.sql` ловит LOW_ANOMALY на 90% drop.
- [ ] `freshness_check.py` группирует breaches по severity + шлёт в Slack/PagerDuty по mapping.
- [ ] `alert_routing.yml` проходит `amtool check-config`.
- [ ] DAG запланирован каждые 30 минут (`schedule_interval='*/30 * * * *'`).
