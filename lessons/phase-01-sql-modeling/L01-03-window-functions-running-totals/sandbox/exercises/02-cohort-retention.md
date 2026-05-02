# Exercise 02 — cohort retention

Цель: классическая cohort-table с retention по неделям.

1. CTE `first_order_per_customer` — `min(order_ts)::date` per customer_id.
2. CTE `weekly_cohort` — `date_trunc('week', cohort_day) AS cohort_week`.
3. CTE `orders_with_weeks_since` — для каждого order: `(order_ts::date - cohort_day) / 7 AS weeks_since_cohort`.
4. Финал: `cohort_week, weeks_since_cohort, count(DISTINCT customer_id) AS retained`.
5. Pivot в Excel/Streamlit/Metabase для визуализации.

## Размышление

- Что значит «retention 30%» на 4-й неделе? *Из тех, кто впервые купил в этой когорте, 30% сделали хоть один заказ ровно через 4 недели после signup-week.*
- Чем отличается retention от churn? *Retention = сохранили; churn = ушли. Сумма — 100%, но измеряют разное (retention — позитивная метрика, churn — leakage).*
