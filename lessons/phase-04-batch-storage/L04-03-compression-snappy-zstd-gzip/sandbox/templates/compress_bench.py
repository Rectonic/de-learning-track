"""Compression matrix benchmark on Retail 360 orders."""
from __future__ import annotations

import time
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq


def make_orders(n: int = 1_000_000) -> pa.Table:
    rng = np.random.default_rng(42)
    return pa.table({
        "order_id": [f"O{i:08d}" for i in range(n)],
        "customer_id": [f"C{i % 10000:06d}" for i in range(n)],
        "amount_cents": rng.integers(100, 100_000, n).astype("int64"),
        "status": rng.choice(["paid", "pending", "cancelled", "refunded"], n).tolist(),
    })


CODECS = [
    ("none", None),
    ("snappy", None),
    ("gzip", 6),
    ("zstd", 3),
    ("zstd", 9),
]


def main() -> None:
    out = Path("./compress_data")
    out.mkdir(exist_ok=True)
    tbl = make_orders()
    print(f"{'codec':<12} {'level':>6} {'size_mb':>10} {'write_s':>10} {'read_s':>10}")
    for codec, level in CODECS:
        path = out / f"orders_{codec}_{level or ''}.parquet"
        t = time.perf_counter()
        if level is None:
            pq.write_table(tbl, path, compression=codec)
        else:
            pq.write_table(tbl, path, compression=codec, compression_level=level)
        write_s = time.perf_counter() - t
        size_mb = path.stat().st_size / 1024 / 1024
        runs = []
        for _ in range(3):
            t = time.perf_counter()
            pq.read_table(path)
            runs.append(time.perf_counter() - t)
        read_s = sorted(runs)[1]
        print(f"{codec:<12} {str(level or '-'):>6} {size_mb:>10.1f} {write_s:>10.3f} {read_s:>10.3f}")


if __name__ == "__main__":
    main()
