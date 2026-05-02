"""Round-trip и schema тесты."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import pyarrow as pa

from .parquet_writer import read_parquet, read_parquet_columns, write_parquet
from .schema import ORDERS_SCHEMA


def make_row(i: int) -> dict:
    return {
        "order_id": f"o{i}",
        "customer_id": f"c{i % 100}",
        "store_id": "s1",
        "amount_cents": 100 * i,
        "currency": "USD",
        "status": "paid",
        "ordered_at": datetime(2026, 4, 28, 10, tzinfo=timezone.utc),
        "paid_at": None,
    }


def test_round_trip(tmp_path: Path) -> None:
    rows = [make_row(i) for i in range(50)]
    path = tmp_path / "orders.parquet"

    n = write_parquet(rows, ORDERS_SCHEMA, path)
    assert n == 50

    table = read_parquet(path)
    assert table.num_rows == 50
    assert table.schema.equals(ORDERS_SCHEMA)


def test_column_pruning(tmp_path: Path) -> None:
    rows = [make_row(i) for i in range(10)]
    path = tmp_path / "orders.parquet"
    write_parquet(rows, ORDERS_SCHEMA, path)

    table = read_parquet_columns(path, ["order_id", "amount_cents"])
    assert table.column_names == ["order_id", "amount_cents"]


def test_empty_rows_no_file(tmp_path: Path) -> None:
    path = tmp_path / "orders.parquet"
    n = write_parquet([], ORDERS_SCHEMA, path)
    assert n == 0
    assert not path.exists()


def test_atomic_no_partial_file(tmp_path: Path) -> None:
    """tmp файлы не остаются после успешной записи."""
    rows = [make_row(i) for i in range(5)]
    path = tmp_path / "orders.parquet"
    write_parquet(rows, ORDERS_SCHEMA, path)

    tmp_files = list(tmp_path.glob("*.parquet.tmp"))
    assert tmp_files == []


def test_paid_at_nullable(tmp_path: Path) -> None:
    """Mixed None/datetime в paid_at должен работать со схемой."""
    rows = [
        {**make_row(0), "paid_at": None},
        {**make_row(1), "paid_at": datetime(2026, 4, 28, 11, tzinfo=timezone.utc)},
    ]
    path = tmp_path / "orders.parquet"
    write_parquet(rows, ORDERS_SCHEMA, path)
    table = read_parquet(path)
    paid = table.column("paid_at").to_pylist()
    assert paid[0] is None
    assert paid[1] is not None
