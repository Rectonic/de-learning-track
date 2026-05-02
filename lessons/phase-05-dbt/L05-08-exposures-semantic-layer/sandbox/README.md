# Sandbox — L05-08 Exposures & metrics

## Файлы
- `templates/exposures.yml`
- `templates/semantic.yml`

## Run
```bash
cp templates/exposures.yml models/
cp templates/semantic.yml models/semantic/
dbt parse
dbt docs generate && dbt docs serve

# Build only what feeds the dashboard
dbt build --select +exposure:weekly_revenue_dashboard
```
