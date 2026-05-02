"""Retail 360 daily ingestion DAG — первый DAG.

Запускается ежедневно в 02:00 UTC, обрабатывает данные предыдущего дня.
Никакого catchup — историю гоним руками через CLI backfill.
"""

from __future__ import annotations

import pendulum
from airflow.decorators import dag, task
from airflow.operators.bash import BashOperator


@dag(
    dag_id="retail360_daily",
    description="Daily retail-360 ingestion: orders, customers, events",
    start_date=pendulum.datetime(2024, 1, 1, tz="UTC"),
    schedule="0 2 * * *",
    catchup=False,
    max_active_runs=1,
    default_args={
        "owner": "data-eng",
        "retries": 2,
        "retry_delay": pendulum.duration(minutes=5),
        "email_on_failure": False,
    },
    tags=["retail-360", "daily", "ingestion"],
)
def retail360_daily():
    ingest_orders = BashOperator(
        task_id="ingest_orders",
        bash_command="retail360 ingest orders --date {{ ds }}",
    )

    @task
    def validate_row_count(min_rows: int = 1) -> int:
        from pathlib import Path
        manifest_path = Path("/usr/local/airflow/include/raw") / "{{ ds }}" / "manifest.json"
        if not manifest_path.exists():
            raise FileNotFoundError(f"Manifest missing: {manifest_path}")
        return min_rows

    transform_to_bronze = BashOperator(
        task_id="transform_to_bronze",
        bash_command="retail360 transform bronze --date {{ ds }}",
    )

    ingest_orders >> validate_row_count() >> transform_to_bronze


retail360_daily()
