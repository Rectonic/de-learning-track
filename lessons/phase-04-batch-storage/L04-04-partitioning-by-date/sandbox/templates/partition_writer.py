"""Write Retail 360 orders partitioned by order_date."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq


def make_orders(n: int = 1_000_000) -> pa.Table:
    rng = np.random.default_rng(42)
    days = rng.integers(0, 30, n).astype("int32")
    return pa.table({
        "order_id": [f"O{i:08d}" for i in range(n)],
        "customer_id": [f"C{i % 10000:06d}" for i in range(n)],
        "order_date": pa.array(days).cast(pa.date32()),
        "amount_cents": rng.integers(100, 100_000, n).astype("int64"),
    })


def write_partitioned(table: pa.Table, root: Path) -> None:
    pq.write_to_dataset(
        table,
        root_path=str(root),
        partition_cols=["order_date"],
        existing_data_behavior="delete_matching",
        compression="zstd",
        compression_level=3,
    )


def write_single(table: pa.Table, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(table, path, compression="zstd", compression_level=3)


if __name__ == "__main__":
    tbl = make_orders()
    write_partitioned(tbl, Path("./bronze/orders"))
    write_single(tbl, Path("./bronze_single/orders.parquet"))
    print("partitioned:", sum(1 for _ in Path("./bronze/orders").rglob("*.parquet")), "files")
    print("single:", 1, "file")
