"""FileSensor: ждём появления файла в локальной FS."""

from __future__ import annotations

import pendulum
from airflow.decorators import dag
from airflow.sensors.filesystem import FileSensor
from airflow.operators.bash import BashOperator


@dag(
    dag_id="file_sensor_demo",
    start_date=pendulum.datetime(2024, 1, 1, tz="UTC"),
    schedule=None,
    catchup=False,
    tags=["example", "sensor"],
)
def file_sensor_demo():
    wait = FileSensor(
        task_id="wait_for_file",
        filepath="/tmp/expected_file.txt",
        poke_interval=15,
        timeout=600,
        mode="reschedule",
    )

    process = BashOperator(
        task_id="process",
        bash_command="echo 'File arrived'; rm -f /tmp/expected_file.txt",
    )

    wait >> process


file_sensor_demo()
