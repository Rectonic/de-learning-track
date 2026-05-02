"""Demo small files problem.

Generates 100k orders, partitions by order_id (BAD) vs order_date (GOOD).
Reports file count + listing time.
"""
from __future__ import annotations

import time
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq


def make_orders(n: int = 100_000) -> pa.Table:
    rng = np.random.default_rng(42)
    return pa.table({
        "order_id": [f"O{i:08d}" for i in range(n)],
        "customer_id": [f"C{i % 1000:04d}" for i in range(n)],
        "order_date": pa.array(rng.integers(0, 30, n).astype("int32")).cast(pa.date32()),
        "amount_cents": rng.integers(100, 100_000, n).astype("int64"),
    })


def write_and_time(tbl: pa.Table, root: Path, partition_cols: list[str]) -> tuple[int, float]:
    if root.exists():
        for p in root.rglob("*"):
            if p.is_file():
                p.unlink()
    pq.write_to_dataset(
        tbl, root_path=str(root), partition_cols=partition_cols,
        existing_data_behavior="delete_matching",
    )
    t = time.perf_counter()
    files = list(root.rglob("*.parquet"))
    elapsed = time.perf_counter() - t
    return len(files), elapsed


if __name__ == "__main__":
    tbl = make_orders()
    bad_n, bad_t = write_and_time(tbl, Path("./bad_partition"), ["order_id"])
    good_n, good_t = write_and_time(tbl, Path("./good_partition"), ["order_date"])
    print(f"BAD  (by order_id):   {bad_n:>7} files, list took {bad_t:.3f}s")
    print(f"GOOD (by order_date): {good_n:>7} files, list took {good_t:.3f}s")
