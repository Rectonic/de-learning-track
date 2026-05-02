"""PySpark baseline: read parquet, aggregate, write parquet.

Run:
    pip install pyspark
    python aggregations.py
Spark UI: http://localhost:4040 пока процесс жив.
"""

from __future__ import annotations

from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql import functions as F


ROOT = Path("/tmp/retail360-spark")
BRONZE = ROOT / "bronze" / "orders"
SILVER = ROOT / "silver" / "revenue_by_country"


def build_spark() -> SparkSession:
    return (
        SparkSession.builder
        .appName("retail360-baseline")
        .master("local[*]")
        .config("spark.sql.shuffle.partitions", "8")
        .config("spark.sql.adaptive.enabled", "true")
        .getOrCreate()
    )


def seed_bronze(spark: SparkSession) -> None:
    if BRONZE.exists():
        return
    rows = [
        (f"o-{i}", "US" if i % 2 == 0 else "DE", 12.5 * i, "paid" if i % 5 else "refunded")
        for i in range(10_000)
    ]
    df = spark.createDataFrame(rows, ["order_id", "country", "amount_usd", "status"])
    df.write.mode("overwrite").parquet(str(BRONZE))


def main() -> None:
    spark = build_spark()
    seed_bronze(spark)

    df = spark.read.parquet(str(BRONZE))

    revenue = (
        df.filter(F.col("status") == "paid")
        .groupBy("country")
        .agg(F.sum("amount_usd").alias("revenue_usd"),
             F.count("*").alias("orders_count"))
        .orderBy(F.col("revenue_usd").desc())
    )

    revenue.explain()       # видим physical plan
    revenue.show()

    revenue.write.mode("overwrite").parquet(str(SILVER))
    print(f"wrote {SILVER}")
    spark.stop()


if __name__ == "__main__":
    main()
