# Sandbox — L05-01 dbt init

## Файлы
- `templates/dbt_project.yml`
- `templates/profiles.yml`
- `templates/_sources.yml`
- `templates/stg_orders.sql`
- `templates/fct_orders.sql`

## Setup
```bash
pip install dbt-core dbt-duckdb
mkdir retail360_dbt && cd retail360_dbt
cp ../templates/dbt_project.yml ./
mkdir -p models/staging models/marts/core
cp ../templates/_sources.yml models/staging/
cp ../templates/stg_orders.sql models/staging/
cp ../templates/fct_orders.sql models/marts/core/
mkdir -p ~/.dbt && cp ../templates/profiles.yml ~/.dbt/
```

## Run
```bash
dbt debug
dbt run
dbt docs generate && dbt docs serve
```

Открой http://localhost:8080 → DAG visualization.
