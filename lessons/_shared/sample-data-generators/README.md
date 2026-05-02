# Retail 360 — синтетические данные

Сквозной домен курса. Все уроки используют эти схемы и эти таблицы.

## Сущности

| Таблица | Назначение | Источник | Volume |
|---|---|---|---|
| `customers` | Клиенты, SCD2-кандидат | OLTP | 50k |
| `products` | Каталог товаров с категориями | OLTP | 5k |
| `stores` | 200 точек продаж по 12 регионам | OLTP | 200 |
| `orders` | Заказы (header) | OLTP | 1M |
| `order_items` | Строки заказов | OLTP | 4M |
| `inventory_snapshots` | Ежедневные снимки остатков | OLTP daily | 365 × 200 × 5k = много, поэтому семплируется |
| `events_clickstream` | События кликстрима | API/Kafka | 5M |
| `marketing_spend` | Рекламные расходы по каналам | API | 50k |

## Запуск

```bash
cd lessons/_shared/sample-data-generators
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python generate_retail360.py --rows-multiplier 1 --output ./out/
```

`--rows-multiplier 0.1` уменьшает объём в 10 раз (для слабых машин).
`--output` — куда писать CSV/Parquet.

## Что генерится

- `out/csv/customers.csv`, `orders.csv`, …
- `out/parquet/customers.parquet` (Hive-partitioned: `region=`, `order_date=`).
- `out/seeds/postgres/init.sql` — DDL + COPY для уроков с Postgres.
- `out/json/events_*.jsonl` — события для Kafka (1 строка = 1 событие).

## Преднамеренные аномалии (для DQ-уроков)

- 0.3% дубликатов в `orders` (одинаковый `order_id`, разные `created_at`).
- 0.1% NULL в `customer_id` у `orders`.
- 5% «late events» в `events_clickstream` с `event_time` отстающим на 1–14 дней.
- Один регион (`EMEA-North`) аномально skewed по объёму (используется в L07-04).
- 12 customers с тремя версиями `address` (для SCD2 в L01-06).

Полный список и offsets — в `ANOMALIES.md`.
