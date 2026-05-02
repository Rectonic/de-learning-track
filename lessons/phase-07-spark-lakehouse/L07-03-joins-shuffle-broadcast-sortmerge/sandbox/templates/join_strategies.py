"""Join strategies — три эксперимента: BHJ, SMJ, SMJ vs AQE-converted."""

from __future__ import annotations

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.functions import broadcast


def build_spark(aqe: bool = True) -> SparkSession:
    return (
        SparkSession.builder
        .appName("join-strategies")
        .master("local[*]")
        .config("spark.sql.shuffle.partitions", "8")
        .config("spark.sql.adaptive.enabled", "true" if aqe else "false")
        .getOrCreate()
    )


def main() -> None:
    spark = build_spark()

    orders = spark.range(1_000_000).withColumn(
        "country_code", F.when(F.col("id") % 2 == 0, "US").otherwise("DE")
    ).withColumn("amount_usd", F.col("id").cast("double") * 0.5)

    countries_small = spark.createDataFrame(
        [("US", "United States"), ("DE", "Germany")], ["code", "name"]
    )

    print("=== 1. Default (small dim) → expect BroadcastHashJoin ===")
    j1 = orders.join(countries_small, orders.country_code == countries_small.code)
    j1.explain()
    j1.count()

    print("\n=== 2. Force SortMergeJoin (turn off broadcast) ===")
    spark.conf.set("spark.sql.autoBroadcastJoinThreshold", "-1")
    j2 = orders.join(countries_small, orders.country_code == countries_small.code)
    j2.explain()
    j2.count()

    print("\n=== 3. Explicit broadcast hint ===")
    spark.conf.set("spark.sql.autoBroadcastJoinThreshold", "10MB")
    j3 = orders.join(broadcast(countries_small), orders.country_code == countries_small.code)
    j3.explain()
    j3.count()

    spark.stop()


if __name__ == "__main__":
    main()
