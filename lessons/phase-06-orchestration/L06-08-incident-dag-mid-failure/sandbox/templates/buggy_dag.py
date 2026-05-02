"""Buggy DAG for incident drill.

`transform` task намеренно делит на 0 когда rowcount=0 (симулирует source maintenance).
Цель: пройти 5 фаз incident protocol.
"""

from __future__ import annotations

from pathlib import Path

import pendulum
from airflow.decorators import dag, task


@dag(
    dag_id="incident_drill",
    start_date=pendulum.datetime(2024, 1, 1, tz="UTC"),
    schedule=None,
    catchup=False,
    default_args={"retries": 1},
    tags=["drill", "incident"],
)
def incident_drill():

    @task
    def fetch(ds: str) -> int:
        # Симулируем maintenance window — API вернул 0 rows
        return 0

    @task
    def transform(rowcount: int, ds: str) -> dict:
        # BUG: не защищаемся от 0 rows
        avg = 100 / rowcount
        return {"avg": avg, "ds": ds}

    @task
    def load_to_warehouse(metrics: dict) -> str:
        Path(f"/tmp/loaded_{metrics['ds']}.flag").write_text(str(metrics))
        return "loaded"

    rows = fetch("{{ ds }}")
    metrics = transform(rows, "{{ ds }}")
    load_to_warehouse(metrics)


incident_drill()
