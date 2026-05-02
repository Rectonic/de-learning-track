{{ config(materialized='view') }}

-- Point-in-time dim_customers using snapshot.
-- Used for joining facts as-of order_date.

select
    customer_id,
    email,
    country_code,
    customer_tier,
    dbt_valid_from as valid_from,
    coalesce(dbt_valid_to, '9999-12-31'::timestamp) as valid_to,
    dbt_scd_id as customer_version_id
from {{ ref('customers_snapshot') }}
