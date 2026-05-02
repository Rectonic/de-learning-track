"""Dataset chain: producer + 2 consumers, триггерящихся декларативно."""

from __future__ import annotations

import pendulum
from airflow.datasets import Dataset
from airflow.decorators import dag
from airflow.operators.bash import BashOperator


ORDERS_DATASET = Dataset("s3://retail360/bronze/orders/")


@dag(
    dag_id="producer_orders",
    start_date=pendulum.datetime(2024, 1, 1, tz="UTC"),
    schedule="0 1 * * *",
    catchup=False,
    tags=["example", "dataset", "producer"],
)
def producer_orders():
    BashOperator(
        task_id="update_orders",
        bash_command='echo "produced bronze/orders for {{ ds }}"',
        outlets=[ORDERS_DATASET],
    )


@dag(
    dag_id="consumer_dbt_marts",
    start_date=pendulum.datetime(2024, 1, 1, tz="UTC"),
    schedule=[ORDERS_DATASET],
    catchup=False,
    tags=["example", "dataset", "consumer"],
)
def consumer_dbt_marts():
    BashOperator(
        task_id="run_dbt_marts",
        bash_command='echo "dbt run --select +fct_orders"',
    )


@dag(
    dag_id="consumer_quality_checks",
    start_date=pendulum.datetime(2024, 1, 1, tz="UTC"),
    schedule=[ORDERS_DATASET],
    catchup=False,
    tags=["example", "dataset", "consumer"],
)
def consumer_quality_checks():
    BashOperator(
        task_id="quality_checks",
        bash_command='echo "dbt test --select source:raw_oltp.orders"',
    )


producer_orders()
consumer_dbt_marts()
consumer_quality_checks()
