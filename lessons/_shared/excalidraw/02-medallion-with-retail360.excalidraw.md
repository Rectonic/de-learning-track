---
tags: [diagram, medallion, retail-360, phase-04]
---

# Medallion architecture — Retail 360

Зарезервирован под Phase 04 ([[L04-01]]+). Здесь stub-версия для Phase 01 контекста (особенно [[L01-09-dedup-patterns]] и [[L01-10-sql-mystery-revenue-mismatch]]).

```mermaid
flowchart TB
    subgraph Sources
      S1[OLTP Postgres]
      S2[Salesforce API]
      S3[Stripe webhooks]
      S4[CSV from finance]
    end

    subgraph Raw "RAW · immutable · partitioned by load_date"
      R1[s3://retail360/raw/orders/load_date=...]
      R2[s3://retail360/raw/customers/...]
      R3[s3://retail360/raw/payments/...]
    end

    subgraph Bronze "BRONZE · clean schemas · dedup"
      B1[bronze.orders<br/>dedup by order_id<br/>tiebreaker: updated_at, source_priority]
      B2[bronze.customers]
      B3[bronze.payments]
    end

    subgraph Silver "SILVER · conformed · SCD2 dims"
      D1[dim_customer SCD2]
      D2[dim_store SCD2]
      D3[dim_product SCD1]
      F1[fct_orders<br/>grain: order_line × day]
    end

    subgraph Gold "GOLD · marts · metrics"
      G1[gold.fct_orders_daily]
      G2[gold.customer_360]
      G3[gold.product_performance]
    end

    Sources -->|ingest| Raw
    Raw -->|dedup, validate| Bronze
    Bronze -->|join, conform| Silver
    Silver -->|aggregate| Gold

    Gold --> BI[BI: Metabase / Looker / Tableau]
    Gold --> ML[ML feature store]
    Gold --> API[Reverse-ETL → Salesforce]
```

## Где применяется dedup (см. [[L01-09-dedup-patterns]])

Dedup живёт **на bronze, не в каждом запросе**. Один `tiebreaker chain` для всей таблицы → единый contract. Запросы поверх — простые.

## Где применяется revenue mystery (см. [[L01-10-sql-mystery-revenue-mismatch]])

Расхождение метрик дебажится **снизу вверх**: raw count → bronze sum → silver fact join → gold aggregate. Ровно один уровень даст delta — это root cause.
