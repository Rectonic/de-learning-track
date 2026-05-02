{{ config(
    materialized='incremental',
    unique_key='order_id',
    incremental_strategy='merge',
    on_schema_change='sync_all_columns',
    tags=['core', 'incremental']
) }}

with orders as (
    select * from {{ ref('stg_orders') }}

    {% if is_incremental() %}
        where ordered_at > (
            select coalesce(max(ordered_at), '1900-01-01'::timestamp) - interval '3 hours'
            from {{ this }}
        )
    {% endif %}
),
customers as (
    select * from {{ ref('stg_customers') }}
)
select
    o.order_id,
    o.customer_id,
    c.country_code,
    o.order_date,
    o.amount_usd,
    o.status,
    o.ordered_at,
    o.paid_at,
    case when o.status = 'paid' then o.amount_usd else 0 end as paid_amount_usd,
    current_timestamp as dbt_loaded_at
from orders o
left join customers c using (customer_id)
