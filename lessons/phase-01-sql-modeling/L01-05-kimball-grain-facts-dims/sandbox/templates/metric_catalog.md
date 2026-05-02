# Metric catalog — Retail 360

> Источник правды для всех метрик в DWH. Если метрики нет здесь — её **не существует** для отчётов.

## net_revenue
- **Описание:** выручка с учётом возвратов, без отменённых.
- **SQL:**
  ```sql
  sum(amount_cents) FILTER (WHERE status NOT IN ('cancelled', 'returned')) / 100.0
  ```
- **Grain:** считается на любом уровне группировки fct_orders (день, страна, продукт).
- **Owner:** Finance team.

## gross_revenue
- **Описание:** выручка включая возвраты, без отменённых.
- **SQL:**
  ```sql
  sum(amount_cents) FILTER (WHERE status != 'cancelled') / 100.0
  ```
- **Grain:** как net.
- **Owner:** Marketing team.

## active_customers_30d
- **Описание:** уникальные customer_id с заказом за последние 30 дней.
- **SQL:**
  ```sql
  count(DISTINCT customer_sk) FILTER (
      WHERE order_ts >= current_date - INTERVAL '30 days'
  )
  ```
- **Grain:** дата отчёта (rolling 30d).
- **Owner:** Product team.

## avg_order_value
- **Описание:** средний чек.
- **SQL:**
  ```sql
  sum(amount_cents) / count(DISTINCT order_id) / 100.0
  ```
- **Grain:** период (день/месяц/квартал).
- **Note:** не avg(amount_cents) per row — это даст avg на линию, не на заказ.
- **Owner:** Marketing team.

## return_rate
- **Описание:** доля возвращённых заказов.
- **SQL:**
  ```sql
  count(*) FILTER (WHERE status = 'returned')::float / count(*)
  ```
- **Owner:** Operations team.
