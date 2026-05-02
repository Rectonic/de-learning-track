# Sandbox — L05-07 Seeds

## Файлы
- `templates/country_codes.csv`
- `templates/_seeds.yml`

## Run
```bash
cp templates/country_codes.csv seeds/
cp templates/_seeds.yml seeds/
dbt seed --full-refresh
dbt test --select country_codes
```

## Use в model
```sql
select o.*, cc.region, cc.currency
from {{ ref('stg_orders') }} o
left join {{ ref('country_codes') }} cc
  on cc.country_code = o.country_code
```
