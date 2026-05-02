# Sandbox — L06-06

```bash
echo "astronomer-cosmos>=1.5.0" >> orchestration/requirements.txt
echo "dbt-postgres" >> orchestration/requirements.txt   # или dbt-duckdb
cp templates/cosmos_dbt_dag.py orchestration/dags/

# Скопируй dbt project из L05-01
cp -r ../../phase-05-dbt/L05-01-dbt-init-sources-staging/sandbox/templates orchestration/dags/dbt/retail360
# поправь dbt_project.yml profile: retail360

astro dev restart
```

В UI → Admin → Connections добавь `postgres_warehouse` (или замени маппинг на `DuckDBUserPasswordProfileMapping` из cosmos.profiles).

UI → DAG `cosmos_dbt_marts` → Graph → видишь dbt модели как отдельные tasks.

## Acceptance

- [ ] DAG парсится без ошибок.
- [ ] Каждая модель = отдельный task в graph view.
- [ ] Тесты — отдельные tasks (можно отдельно retry'ить).
- [ ] Понимаешь, какие селекторы применяются.
