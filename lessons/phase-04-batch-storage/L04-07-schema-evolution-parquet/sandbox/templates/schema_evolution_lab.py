"""Schema evolution lab.

Creates 3 partitions with evolving schema:
- 2026-04-01: order_id, amount_cents (int32)
- 2026-04-02: order_id, amount_cents (int32), coupon_code (str, optional)
- 2026-04-03: order_id, amount_cents (int64), coupon_code (str), tax_cents (int64)

Reads naively (fails) and with unify_schemas=True (succeeds).
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

import pyarrow as pa
import pyarrow.dataset as ds
import pyarrow.parquet as pq


def write_partition(root: Path, day: date, table: pa.Table) -> None:
    p = root / f"order_date={day.isoformat()}"
    p.mkdir(parents=True, exist_ok=True)
    pq.write_table(table, p / "part-000.parquet")


def setup(root: Path) -> None:
    if root.exists():
        for f in root.rglob("*"):
            if f.is_file():
                f.unlink()

    write_partition(root, date(2026, 4, 1), pa.table({
        "order_id": pa.array(["A1", "A2"]),
        "amount_cents": pa.array([100, 200], type=pa.int32()),
    }))
    write_partition(root, date(2026, 4, 2), pa.table({
        "order_id": pa.array(["B1", "B2"]),
        "amount_cents": pa.array([300, 400], type=pa.int32()),
        "coupon_code": pa.array([None, "X10"], type=pa.string()),
    }))
    write_partition(root, date(2026, 4, 3), pa.table({
        "order_id": pa.array(["C1", "C2"]),
        "amount_cents": pa.array([500, 600], type=pa.int64()),
        "coupon_code": pa.array(["Y20", None], type=pa.string()),
        "tax_cents": pa.array([50, 60], type=pa.int64()),
    }))


def read_unified(root: Path) -> pa.Table:
    dataset = ds.dataset(str(root), format="parquet", partitioning="hive")
    return dataset.to_table()


if __name__ == "__main__":
    root = Path("./schema_lab")
    setup(root)
    print("== unified read ==")
    tbl = read_unified(root)
    print(tbl.schema)
    print(tbl.to_pandas())
