"""Benchmark CSV vs Parquet vs ORC.

Generates 1M Retail 360 orders, writes 3 formats, runs identical query.
"""
from __future__ import annotations

import time
from pathlib import Path

import duckdb
import pyarrow as pa
import pyarrow.csv as pcsv
import pyarrow.orc as porc
import pyarrow.parquet as pq


def make_orders(n: int = 1_000_000) -> pa.Table:
    import numpy as np
    rng = np.random.default_rng(42)
    return pa.table({
        "order_id": [f"O{i:08d}" for i in range(n)],
        "customer_id": [f"C{i % 10000:06d}" for i in range(n)],
        "order_date": pa.array(rng.integers(0, 365, n).astype("int32")).cast(pa.date32()),
        "amount_cents": rng.integers(100, 100_000, n).astype("int64"),
        "status": rng.choice(["paid", "pending", "cancelled", "refunded"], n, p=[0.8, 0.12, 0.05, 0.03]).tolist(),
    })


def write_all(table: pa.Table, out: Path) -> dict[str, Path]:
    out.mkdir(parents=True, exist_ok=True)
    paths = {}

    csv_path = out / "orders.csv"
    pcsv.write_csv(table, csv_path)
    paths["csv"] = csv_path

    parq_path = out / "orders.parquet"
    pq.write_table(table, parq_path, compression="snappy")
    paths["parquet"] = parq_path

    orc_path = out / "orders.orc"
    porc.write_table(table, orc_path, compression="zlib")
    paths["orc"] = orc_path

    return paths


def bench(paths: dict[str, Path]) -> None:
    con = duckdb.connect()
    queries = {
        "csv": f"SELECT order_date, SUM(amount_cents) FROM read_csv_auto('{paths['csv']}') GROUP BY order_date",
        "parquet": f"SELECT order_date, SUM(amount_cents) FROM read_parquet('{paths['parquet']}') GROUP BY order_date",
        "orc": f"SELECT order_date, SUM(amount_cents) FROM read_orc('{paths['orc']}') GROUP BY order_date",
    }

    print(f"{'format':<10} {'size_mb':>10} {'median_s':>10}")
    for fmt, q in queries.items():
        size_mb = paths[fmt].stat().st_size / 1024 / 1024
        runs = []
        for _ in range(3):
            t = time.perf_counter()
            con.execute(q).fetchall()
            runs.append(time.perf_counter() - t)
        median = sorted(runs)[1]
        print(f"{fmt:<10} {size_mb:>10.1f} {median:>10.3f}")


if __name__ == "__main__":
    out = Path("./bench_data")
    print("generating 1M orders...")
    tbl = make_orders()
    paths = write_all(tbl, out)
    bench(paths)
