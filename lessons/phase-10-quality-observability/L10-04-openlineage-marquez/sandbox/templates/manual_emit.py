"""L10-04 — manual OpenLineage emit для скрипта без встроенной интеграции.

Эмитит START + COMPLETE для job 'csv_to_parquet', который читает
s3://retail360-bronze/orders/orders.csv и пишет
s3://retail360-silver/orders/orders.parquet.

Usage:
    pip install openlineage-python
    docker compose -f marquez-compose.yml up -d
    python manual_emit.py
"""

from __future__ import annotations

import sys
import uuid
from datetime import datetime, timezone

from openlineage.client import OpenLineageClient
from openlineage.client.event_v2 import Dataset, Job, Run, RunEvent, RunState
from openlineage.client.facet_v2 import (
    nominal_time_run,
    schema_dataset,
    source_code_location_job,
    sql_job,
)


NAMESPACE = "retail360-batch"
JOB_NAME = "csv_to_parquet.orders"


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def main() -> int:
    client = OpenLineageClient(url="http://localhost:5000")

    run_id = str(uuid.uuid4())
    run = Run(
        runId=run_id,
        facets={
            "nominalTime": nominal_time_run.NominalTimeRunFacet(
                nominalStartTime=now_iso()
            ),
        },
    )
    job = Job(
        namespace=NAMESPACE,
        name=JOB_NAME,
        facets={
            "sourceCodeLocation": source_code_location_job.SourceCodeLocationJobFacet(
                type="git",
                url="https://github.com/example/retail-360-data-platform",
            ),
        },
    )

    inputs = [
        Dataset(
            namespace="s3://retail360-bronze",
            name="orders/orders.csv",
            facets={
                "schema": schema_dataset.SchemaDatasetFacet(
                    fields=[
                        schema_dataset.SchemaDatasetFacetFields(name="order_id", type="STRING"),
                        schema_dataset.SchemaDatasetFacetFields(name="user_id", type="STRING"),
                        schema_dataset.SchemaDatasetFacetFields(name="amount", type="DECIMAL"),
                        schema_dataset.SchemaDatasetFacetFields(name="ts", type="TIMESTAMP"),
                    ]
                )
            },
        )
    ]
    outputs = [
        Dataset(
            namespace="s3://retail360-silver",
            name="orders/orders.parquet",
        )
    ]

    # 1) START event
    client.emit(
        RunEvent(
            eventType=RunState.START,
            eventTime=now_iso(),
            run=run,
            job=job,
            producer="https://github.com/example/retail-360-data-platform",
            inputs=inputs,
            outputs=outputs,
        )
    )
    print(f"[OL] START emitted runId={run_id}")

    try:
        # === твоя реальная работа ===
        # df = pd.read_csv(...)
        # df.to_parquet(...)
        do_work()

        # 2) COMPLETE event
        client.emit(
            RunEvent(
                eventType=RunState.COMPLETE,
                eventTime=now_iso(),
                run=run,
                job=job,
                producer="https://github.com/example/retail-360-data-platform",
                inputs=inputs,
                outputs=outputs,
            )
        )
        print(f"[OL] COMPLETE emitted runId={run_id}")
        return 0

    except Exception as exc:
        # 3) FAIL event с error facet
        client.emit(
            RunEvent(
                eventType=RunState.FAIL,
                eventTime=now_iso(),
                run=run,
                job=Job(
                    namespace=NAMESPACE,
                    name=JOB_NAME,
                    facets={
                        "sql": sql_job.SQLJobFacet(query=f"-- failed: {exc!r}"),
                    },
                ),
                producer="https://github.com/example/retail-360-data-platform",
                inputs=inputs,
                outputs=[],  # output не материализован
            )
        )
        print(f"[OL] FAIL emitted runId={run_id}: {exc!r}", file=sys.stderr)
        raise


def do_work() -> None:
    """Здесь твоя реальная трансформация."""
    # Симулируем работу: 1 секунду spin
    import time

    time.sleep(1)


if __name__ == "__main__":
    sys.exit(main())
