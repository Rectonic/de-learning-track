"""Pyarrow schemas для Retail 360. Single source of truth для типов."""

from __future__ import annotations

import pyarrow as pa

ORDERS_SCHEMA = pa.schema(
    [
        ("order_id", pa.string()),
        ("customer_id", pa.string()),
        ("store_id", pa.string()),
        ("amount_cents", pa.int64()),
        ("currency", pa.string()),
        ("status", pa.string()),
        ("ordered_at", pa.timestamp("us", tz="UTC")),
        ("paid_at", pa.timestamp("us", tz="UTC")),
    ]
)

CUSTOMERS_SCHEMA = pa.schema(
    [
        ("customer_id", pa.string()),
        ("email", pa.string()),
        ("full_name", pa.string()),
        ("country", pa.string()),
        ("created_at", pa.timestamp("us", tz="UTC")),
    ]
)
