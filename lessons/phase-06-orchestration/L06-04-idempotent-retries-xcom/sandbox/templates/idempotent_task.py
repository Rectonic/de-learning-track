"""Idempotent retail-360 ingestion DAG.

Demonstrates:
- delete_matching write to Parquet partition
- AirflowFailException for deterministic errors
- per-task retry override
- XCom holds path, not data
"""

from __future__ import annotations

from pathlib import Path

import pendulum
import pyarrow as pa
import pyarrow.parquet as pq
from airflow.decorators import dag, task
from airflow.exceptions import AirflowFailException


ROOT = Path("/usr/local/airflow/include/bronze/orders")


@dag(
    dag_id="idempotent_orders",
    start_date=pendulum.datetime(2024, 1, 1, tz="UTC"),
    schedule="0 2 * * *",
    catchup=False,
    max_active_runs=1,
    default_args={
        "retries": 2,
        "retry_delay": pendulum.duration(minutes=5),
        "retry_exponential_backoff": True,
    },
    tags=["retail-360", "idempotent"],
)
def idempotent_orders():

    @task
    def fetch(ds: str) -> str:
        rows = [
            {"order_id": f"o-{ds}-{i}", "order_date": ds, "amount_usd": 12.5 * i}
            for i in range(100)
        ]
        out = Path(f"/tmp/orders_{ds}.json")
        import json
        out.write_text(json.dumps(rows))
        return str(out)

    @task(retries=0)  # deterministic schema check — no retry
    def validate_schema(path: str) -> str:
        import json
        rows = json.loads(Path(path).read_text())
        if not rows or "order_id" not in rows[0]:
            raise AirflowFailException("Schema mismatch: order_id missing")
        return path

    @task
    def write_partition(path: str, ds: str) -> dict:
        import json
        rows = json.loads(Path(path).read_text())
        table = pa.Table.from_pylist(rows)
        ROOT.mkdir(parents=True, exist_ok=True)
        pq.write_to_dataset(
            table,
            root_path=str(ROOT),
            partition_cols=["order_date"],
            existing_data_behavior="delete_matching",
            compression="zstd",
            compression_level=3,
        )
        return {"partition": ds, "rows": len(rows)}

    write_partition(validate_schema(fetch("{{ ds }}")), "{{ ds }}")


idempotent_orders()
