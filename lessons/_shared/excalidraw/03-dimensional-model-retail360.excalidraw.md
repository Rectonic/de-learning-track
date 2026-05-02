---
tags: [diagram, dimensional-model, kimball, retail-360, phase-01]
---

# Dimensional model — Retail 360

Star schema для P1 (analytical DWH). Связан с [[L01-05-kimball-grain-facts-dims]] и [[L01-06-scd2-by-hand]].

```mermaid
erDiagram
    DIM_DATE ||--o{ FCT_ORDERS : on
    DIM_CUSTOMER ||--o{ FCT_ORDERS : places
    DIM_STORE ||--o{ FCT_ORDERS : at
    DIM_PRODUCT ||--o{ FCT_ORDERS : of

    DIM_DATE {
        int date_sk PK
        date date_actual
        int year
        int quarter
        int month
        int iso_week
        boolean is_weekend
    }
    DIM_CUSTOMER {
        bigint customer_sk PK "surrogate"
        bigint customer_id "natural"
        text email
        text country
        timestamp valid_from "SCD2"
        timestamp valid_to "SCD2"
        boolean is_current "SCD2"
    }
    DIM_STORE {
        bigint store_sk PK "surrogate"
        bigint store_id "natural"
        text region
        text country
        timestamp valid_from "SCD2"
        timestamp valid_to "SCD2"
        boolean is_current "SCD2"
    }
    DIM_PRODUCT {
        bigint product_sk PK "surrogate"
        bigint product_id "natural unique"
        text sku
        text category
        int price_cents
    }
    FCT_ORDERS {
        bigint order_id PK
        smallint order_line_no PK
        int date_sk FK
        bigint customer_sk FK
        bigint store_sk FK
        bigint product_sk FK
        int qty
        int unit_price_cents
        bigint amount_cents "qty * unit_price"
        text status
    }
```

## Grain
**fct_orders:** one row per order line per day.

## SCD strategy
- `dim_customer`, `dim_store` — **SCD type 2** (история через valid_from/valid_to).
- `dim_product` — **SCD type 1** (overwrite, история не нужна).
- `dim_date` — статичный.

## Сurrogate keys vs natural keys
- `_sk` (surrogate) — генерируемый суррогатный ключ; меняется при новой версии в SCD2.
- `_id` (natural) — бизнес-ключ из source; стабилен.
- Fact ссылается на `_sk` — это даёт возможность точечно подтягивать историческую версию dim'а.

## Канонический query (revenue по странам клиента на момент заказа)
```sql
SELECT dc.country,
       SUM(f.amount_cents) FILTER (WHERE f.status NOT IN ('cancelled', 'returned'))/100.0 AS net_revenue
FROM fct_orders f
JOIN dim_customer dc ON dc.customer_sk = f.customer_sk
JOIN dim_date dd     ON dd.date_sk = f.date_sk
WHERE dd.date_actual >= '2026-03-01'
GROUP BY dc.country;
```

Историческая country подхватится **автоматически** через customer_sk — если клиент переехал, заказ до переезда будет привязан к старой стране.
