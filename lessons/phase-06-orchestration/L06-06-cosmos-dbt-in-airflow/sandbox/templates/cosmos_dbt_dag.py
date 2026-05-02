"""Cosmos: dbt project as Airflow tasks per-model.

requirements.txt:
    astronomer-cosmos>=1.5.0
"""

from __future__ import annotations

from pathlib import Path

import pendulum
from airflow.decorators import dag
from cosmos import (
    DbtTaskGroup,
    ExecutionConfig,
    ProfileConfig,
    ProjectConfig,
    RenderConfig,
)
from cosmos.constants import LoadMode
from cosmos.profiles import PostgresUserPasswordProfileMapping


DBT_PROJECT_PATH = Path("/usr/local/airflow/dags/dbt/retail360")

profile_config = ProfileConfig(
    profile_name="retail360",
    target_name="dev",
    profile_mapping=PostgresUserPasswordProfileMapping(
        conn_id="postgres_warehouse",
        profile_args={"schema": "analytics"},
    ),
)


@dag(
    dag_id="cosmos_dbt_marts",
    start_date=pendulum.datetime(2024, 1, 1, tz="UTC"),
    schedule="0 4 * * *",
    catchup=False,
    max_active_runs=1,
    tags=["dbt", "cosmos", "retail-360"],
)
def cosmos_dbt_marts():
    DbtTaskGroup(
        group_id="dbt_marts",
        project_config=ProjectConfig(DBT_PROJECT_PATH),
        profile_config=profile_config,
        execution_config=ExecutionConfig(dbt_executable_path="/usr/local/bin/dbt"),
        render_config=RenderConfig(
            load_method=LoadMode.DBT_LS,
            select=["tag:core"],
            exclude=["tag:experimental"],
        ),
        operator_args={
            "install_deps": True,
            "full_refresh": False,
        },
    )


cosmos_dbt_marts()
