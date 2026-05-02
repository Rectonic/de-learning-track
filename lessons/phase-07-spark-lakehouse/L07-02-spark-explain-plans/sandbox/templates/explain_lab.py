"""Explain plans lab — серия запросов с разной оптимизацией."""

from __future__ import annotations

from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql import functions as F


ROOT = Path("/tmp/retail360-spark/explain-lab")


def build_spark() -> SparkSession:
    return (
        SparkSession.builder
        .appName("explain-lab")
        .master("local[*]")
        .config("spark.sql.shuffle.partitions", "8")
        .config("spark.sql.adaptive.enabled", "true")
        .getOrCreate()
    )


def seed(spark: SparkSession) -> None:
    if (ROOT / "orders").exists():
        return
    rows = [
        (i, f"o-{i}", "US" if i % 2 == 0 else "DE", 10.0 * i,
         "paid" if i % 5 else "refunded",
         f"2026-04-{(i % 30) + 1:02d}")
        for i in range(50_000)
    ]
    df = spark.createDataFrame(rows, ["id", "order_id", "country", "amount", "status", "order_date"])
    df.write.partitionBy("order_date").mode("overwrite").parquet(str(ROOT / "orders"))

    countries = [("US", "United States"), ("DE", "Germany")]
    spark.createDataFrame(countries, ["code", "name"]).write.mode("overwrite").parquet(str(ROOT / "countries"))


def main() -> None:
    spark = build_spark()
    seed(spark)
    orders = spark.read.parquet(str(ROOT / "orders"))
    countries = spark.read.parquet(str(ROOT / "countries"))

    print("=== 1. Filter on partition column → expect PartitionFilters ===")
    q1 = orders.filter(F.col("order_date") == "2026-04-15")
    q1.explain()

    print("\n=== 2. Filter on data column → expect PushedFilters ===")
    q2 = orders.filter(F.col("status") == "paid")
    q2.explain()

    print("\n=== 3. Aggregation with shuffle ===")
    q3 = (orders.filter(F.col("status") == "paid")
          .groupBy("country")
          .agg(F.sum("amount").alias("revenue")))
    q3.explain()

    print("\n=== 4. Join — ожидаем BroadcastHashJoin (countries маленькая) ===")
    q4 = orders.join(countries, orders.country == countries.code, "left")
    q4.explain()

    print("\n=== 5. Принудительный SortMergeJoin (без broadcast) ===")
    spark.conf.set("spark.sql.autoBroadcastJoinThreshold", "-1")
    q5 = orders.join(countries, orders.country == countries.code, "left")
    q5.explain()

    spark.stop()


if __name__ == "__main__":
    main()
