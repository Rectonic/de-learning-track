# Преднамеренные аномалии в Retail 360

Используются в DQ-уроках, отладочных сценариях и SQL mystery (L01-10).

| ID | Аномалия | Где | Объём | В каких уроках раскрывается |
|---|---|---|---|---|
| A1 | NULL в `customer_id` у `orders` | `orders.csv`, `orders.parquet` | 0.1% | L02-06, L05-06, L10-01 |
| A2 | Duplicate `order_id` (тот же id, +1 секунда `created_at`) | `orders` | 0.3% | L01-09 (dedup), L05-03 (incremental), L10-02 |
| A3 | Late events (`ingested_at` отстаёт на 1–14 дней от `event_time`) | `events.jsonl` | 5% | L02-06, L08-06, L08-07, L05-03 |
| A4 | Skewed region `EMEA-North` (35% всех orders) | `orders.region` | по дизайну | L07-04 (Spark skew) |
| A5 | Customers с тремя версиями `address` | (создаётся в L01-06 кодом) | 12 customers | L01-06 (SCD2), L05-04 (snapshots) |
| A6 | Inactive products в orders (`product.is_active = false`, но всё равно продавался) | `products` ↔ `order_items` | 2% | L05-06 (custom tests), L10-03 (GE) |
| A7 | Refunded orders с `total_cents > 0` (вместо отрицательного) | `orders` `status='refunded'` | ~5% | L01-10 (revenue mystery) |

## Принцип

Аномалии заложены **семенем**, а не случайно. Тот же `--seed=42` => тот же набор повреждённых строк => квизы и тесты воспроизводятся одинаково на всех машинах.
