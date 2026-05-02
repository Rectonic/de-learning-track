# Sandbox — L05-05 Macros

## Файлы
- `templates/cents_to_dollars.sql` — custom macro.
- `templates/packages.yml` — dbt-utils dep.

## Run
```bash
cp templates/packages.yml ./
cp templates/cents_to_dollars.sql macros/
dbt deps
dbt compile --select stg_orders
cat target/compiled/retail360/models/staging/stg_orders.sql
```

## dbt-utils sample
```sql
select
    {{ dbt_utils.surrogate_key(['order_id', 'item_id']) }} as line_id,
    *
from {{ ref('stg_order_items') }}
```
