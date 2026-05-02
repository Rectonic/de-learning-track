{% snapshot customers_snapshot %}

{{
    config(
      target_schema='snapshots',
      unique_key='customer_id',
      strategy='timestamp',
      updated_at='updated_at',
      invalidate_hard_deletes=True
    )
}}

select
    customer_id,
    email,
    country_code,
    customer_tier,
    updated_at
from {{ source('retail', 'customers') }}

{% endsnapshot %}
