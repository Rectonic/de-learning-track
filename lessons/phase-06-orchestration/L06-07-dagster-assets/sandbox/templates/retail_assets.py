"""Dagster assets — minimal retail-360 pipeline.

dagster dev → http://localhost:3000

requirements:
    dagster>=1.7.0
    dagster-webserver
    pandas
    pyarrow
"""

from __future__ import annotations

import pandas as pd
from dagster import Definitions, asset, AssetExecutionContext


@asset(group_name="retail_360", description="Raw orders from synthetic generator")
def bronze_orders(context: AssetExecutionContext) -> pd.DataFrame:
    df = pd.DataFrame({
        "order_id": [f"o-{i}" for i in range(100)],
        "amount_cents": [1250 * i for i in range(100)],
        "status": ["paid"] * 90 + ["refunded"] * 10,
    })
    context.add_output_metadata({"row_count": len(df)})
    return df


@asset(group_name="retail_360")
def silver_orders(bronze_orders: pd.DataFrame) -> pd.DataFrame:
    df = bronze_orders.copy()
    df["amount_usd"] = df["amount_cents"] / 100
    return df.drop(columns=["amount_cents"])


@asset(group_name="retail_360", description="Daily revenue fact")
def fct_orders_daily(silver_orders: pd.DataFrame) -> pd.DataFrame:
    paid = silver_orders[silver_orders["status"] == "paid"]
    return pd.DataFrame({
        "date": ["2026-04-28"],
        "orders_count": [len(paid)],
        "revenue_usd": [paid["amount_usd"].sum()],
    })


defs = Definitions(assets=[bronze_orders, silver_orders, fct_orders_daily])
