{{ config(materialized='view') }}

with raw as (
    select * from {{ source('retail', 'orders') }}
),
renamed as (
    select
        order_id,
        customer_id,
        order_date,
        amount_cents / 100.0 as amount_usd,
        status,
        ordered_at::timestamp as ordered_at,
        paid_at::timestamp as paid_at
    from raw
)
select * from renamed
