# Sandbox — L10-04

## Up Marquez

```bash
cd sandbox/
docker compose -f templates/marquez-compose.yml up -d
# Подожди ~30s
curl http://localhost:5000/api/v1/namespaces
# {"namespaces": []}

open http://localhost:3000
```

## Test 1 — Manual emit из Python

```bash
pip install openlineage-python
python templates/manual_emit.py
# [OL] START emitted runId=...
# [OL] COMPLETE emitted runId=...
```

В UI: namespace `retail360-batch` → job `csv_to_parquet.orders` → один run COMPLETED.

## Test 2 — Airflow integration

```bash
# в Astro проекте (см. L06-01):
echo 'apache-airflow-providers-openlineage>=1.8.0' >> requirements.txt
cat templates/airflow_openlineage.env >> .env
astro restart

# Trigger DAG
astro deploy
```

В Marquez UI должен появиться namespace `retail360-dev` с jobs из DAG.

## Test 3 — dbt-ol wrapper

```bash
pip install openlineage-dbt
chmod +x templates/dbt-ol-wrapper.sh
cd ../../L05-03-incremental-models/sandbox  # или твой dbt-проект
OPENLINEAGE_URL=http://localhost:5000 \
OPENLINEAGE_NAMESPACE=retail360-dbt \
  dbt-ol run --select fct_orders
```

В UI: namespace `retail360-dbt` → жоб per dbt-модель + column-level lineage.

## Failure injection

Внеси в `manual_emit.py` принудительный `raise RuntimeError("disk full")` в `do_work()`. Запусти. Должен вылететь FAIL event и в UI run будет красным.

## Cleanup

```bash
docker compose -f templates/marquez-compose.yml down -v
```

## Acceptance

- [ ] Marquez UI открывается на `localhost:3000`.
- [ ] `manual_emit.py` создаёт COMPLETED run в namespace `retail360-batch`.
- [ ] Failure-режим даёт FAIL run (красный) с error info.
- [ ] Airflow DAG появляется в UI после trigger.
- [ ] `dbt-ol run` показывает column-level lineage между stg → mart.
- [ ] Документирован kill-switch (`AIRFLOW__OPENLINEAGE__DISABLED=true`).
