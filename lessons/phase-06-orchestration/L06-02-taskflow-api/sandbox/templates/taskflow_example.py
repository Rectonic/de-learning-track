"""TaskFlow example: fan-out по часовым партициям.

Демонстрирует:
- @task декоратор
- автоматический XCom через return/аргументы
- .expand() для динамического fan-out
- прохождение идентификаторов, не данных
"""

from __future__ import annotations

import json
from pathlib import Path

import pendulum
from airflow.decorators import dag, task


@dag(
    dag_id="taskflow_example",
    description="Hourly partition fan-out via TaskFlow + .expand()",
    start_date=pendulum.datetime(2024, 1, 1, tz="UTC"),
    schedule="0 3 * * *",
    catchup=False,
    max_active_runs=1,
    tags=["example", "taskflow"],
)
def taskflow_example():

    @task
    def list_hour_partitions(ds: str) -> list[str]:
        return [f"{ds}/h={h:02d}" for h in range(24)]

    @task
    def process_partition(partition: str) -> dict:
        return {"partition": partition, "rows_processed": 0}

    @task
    def aggregate(results: list[dict]) -> str:
        out = Path("/tmp") / "summary.json"
        out.write_text(json.dumps({"total_partitions": len(results)}, indent=2))
        return str(out)

    partitions = list_hour_partitions("{{ ds }}")
    processed = process_partition.expand(partition=partitions)
    aggregate(processed)


taskflow_example()
