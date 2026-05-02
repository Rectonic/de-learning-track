"""L07-06 — partition pruning lab.

Generates a small partitioned dataset (3 regions x 30 days) и запускает 4 queries:
  Q1 — equality filter      → pruning works
  Q2 — function on col      → pruning broken
  Q3 — multi-level filter   → strong pruning
  Q4 — type mismatch        → pruning broken

Для каждого запроса выводим explain(True) и количество reading directories.
"""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

OUTPUT = Path("/tmp/retail360-spark/pruning-lab")
PARTITIONED = OUTPUT / "orders"


def build_spark() -> SparkSession:
    return (
        SparkSession.builder.appName("retail360-pruning-lab")
        .master("local[*]")
        .config("spark.sql.shuffle.partitions", "4")
        .config("spark.sql.adaptive.enabled", "true")
        .getOrCreate()
    )


def write_dataset(spark: SparkSession) -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    regions = ["US", "DE", "FR"]
    start = date(2026, 4, 1)
    rows = []
    for r in regions:
        for d in range(30):
            day = (start + timedelta(days=d)).isoformat()
            for i in range(50):
                rows.append((r, day, f"order_{r}_{d}_{i}", 100 + i))
    df = spark.createDataFrame(rows, ["region", "order_date", "order_id", "amount"])
    (
        df.write.mode("overwrite")
        .partitionBy("region", "order_date")
        .parquet(str(PARTITIONED))
    )


def banner(title: str) -> None:
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)


def q1_equality(spark: SparkSession) -> None:
    banner("Q1 — equality filter on partition column (pruning EXPECTED)")
    df = spark.read.parquet(str(PARTITIONED))
    filtered = df.filter(F.col("order_date") == "2026-04-15")
    filtered.explain(True)
    print("Count:", filtered.count())
    print("Look for: PartitionFilters: [..., (order_date#... = 2026-04-15)]")


def q2_function_break(spark: SparkSession) -> None:
    banner("Q2 — function on partition column (pruning BROKEN)")
    df = spark.read.parquet(str(PARTITIONED))
    filtered = df.filter(F.year(F.col("order_date")) == 2026)
    filtered.explain(True)
    print("Count:", filtered.count())
    print("Look for: PartitionFilters: []  (year(...) blocks pruning)")
    print("Fix: order_date >= '2026-01-01' AND order_date < '2027-01-01'")


def q3_multi_level(spark: SparkSession) -> None:
    banner("Q3 — multi-level filter (region + date) — strong pruning")
    df = spark.read.parquet(str(PARTITIONED))
    filtered = df.filter(
        (F.col("region") == "US") & (F.col("order_date") == "2026-04-15")
    )
    filtered.explain(True)
    print("Count:", filtered.count())
    print("Should open exactly ONE directory: region=US/order_date=2026-04-15/")


def q4_type_mismatch(spark: SparkSession) -> None:
    banner("Q4 — cast inside filter (pruning BROKEN)")
    df = spark.read.parquet(str(PARTITIONED))
    filtered = df.filter(F.col("order_date").cast("date") == F.lit("2026-04-15").cast("date"))
    filtered.explain(True)
    print("Count:", filtered.count())
    print("cast() blocks pruning. Compare same type without cast.")


def main() -> None:
    spark = build_spark()
    try:
        write_dataset(spark)
        q1_equality(spark)
        q2_function_break(spark)
        q3_multi_level(spark)
        q4_type_mismatch(spark)
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
