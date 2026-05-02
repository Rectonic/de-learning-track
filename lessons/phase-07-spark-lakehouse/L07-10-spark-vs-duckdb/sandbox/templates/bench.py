"""L07-10 — Spark vs DuckDB benchmark.

Generates a Parquet dataset, then runs the same aggregation in both engines
and prints wall time + peak RSS.

Tweak ROWS to make the comparison larger (memory-aware on your laptop).
"""

from __future__ import annotations

import os
import resource
import time
from pathlib import Path

import duckdb
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

DATA = Path("/tmp/retail360-spark/bench-lab/orders")
ROWS = 5_000_000  # ~80–120 MB Parquet


def peak_rss_mb() -> float:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (
        1024 if os.uname().sysname == "Linux" else 1024 * 1024
    )


def generate(spark: SparkSession) -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    df = (
        spark.range(0, ROWS)
        .withColumn("country", F.element_at(F.array(F.lit("US"), F.lit("DE"), F.lit("FR")),
                                            (F.col("id") % 3 + 1).cast("int")))
        .withColumn("amount", (F.col("id") % 1000) + 10.0)
        .withColumn("order_date",
                    F.date_add(F.lit("2026-01-01"), (F.col("id") % 90).cast("int")))
        .drop("id")
    )
    (df.write.mode("overwrite").partitionBy("country").parquet(str(DATA)))


def bench_duckdb() -> float:
    t0 = time.perf_counter()
    duckdb.sql(
        f"""
        SELECT country, order_date, SUM(amount) AS total
        FROM '{DATA}/**/*.parquet'
        WHERE order_date >= DATE '2026-02-01'
        GROUP BY country, order_date
        ORDER BY country, order_date
        """
    ).fetchall()
    return time.perf_counter() - t0


def bench_spark(spark: SparkSession) -> float:
    t0 = time.perf_counter()
    (
        spark.read.parquet(str(DATA))
        .filter("order_date >= '2026-02-01'")
        .groupBy("country", "order_date")
        .sum("amount")
        .collect()
    )
    return time.perf_counter() - t0


def main() -> None:
    spark = (
        SparkSession.builder.appName("retail360-bench")
        .master("local[*]")
        .config("spark.sql.shuffle.partitions", "4")
        .config("spark.sql.adaptive.enabled", "true")
        .getOrCreate()
    )
    try:
        if not any(DATA.glob("country=*")):
            print("== generating ==")
            generate(spark)
        else:
            print(f"== reusing existing data at {DATA} ==")

        # Cold runs first
        print(f"\nROWS = {ROWS:,}")

        d1 = bench_duckdb()
        d2 = bench_duckdb()
        d3 = bench_duckdb()
        print(f"duckdb: {d1:.2f}s, {d2:.2f}s, {d3:.2f}s  (median {sorted([d1, d2, d3])[1]:.2f})")

        s1 = bench_spark(spark)
        s2 = bench_spark(spark)
        s3 = bench_spark(spark)
        print(f"spark : {s1:.2f}s, {s2:.2f}s, {s3:.2f}s  (median {sorted([s1, s2, s3])[1]:.2f})")

        print(f"\npeak RSS: {peak_rss_mb():.0f} MB")
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
