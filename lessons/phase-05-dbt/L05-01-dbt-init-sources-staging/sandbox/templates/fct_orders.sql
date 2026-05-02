{{ config(materialized='table', tags=['core']) }}

with orders as (
    select * from {{ ref('stg_orders') }}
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
    case when o.status = 'paid' then o.amount_usd else 0 end as paid_amount_usd
from orders o
left join customers c using (customer_id)
