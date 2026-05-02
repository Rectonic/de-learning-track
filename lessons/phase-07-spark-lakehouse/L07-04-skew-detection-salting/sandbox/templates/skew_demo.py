"""Skew demo: 90% rows have country='US' → naive join skewed."""

from __future__ import annotations

from pyspark.sql import SparkSession
from pyspark.sql import functions as F


def build_spark(skew_aqe: bool = True) -> SparkSession:
    builder = (
        SparkSession.builder
        .appName("skew-demo")
        .master("local[*]")
        .config("spark.sql.shuffle.partitions", "16")
        .config("spark.sql.adaptive.enabled", "true")
        .config("spark.sql.adaptive.skewJoin.enabled", "true" if skew_aqe else "false")
        .config("spark.sql.adaptive.skewJoin.skewedPartitionFactor", "3")
        .config("spark.sql.adaptive.skewJoin.skewedPartitionThresholdInBytes", "64MB")
    )
    return builder.getOrCreate()


def main() -> None:
    spark = build_spark()

    # Skewed fact: 90% US, 10% распределено по 9 странам
    fact = spark.range(10_000_000).withColumn(
        "country",
        F.when(F.col("id") % 10 == 0, F.element_at(F.array(*[F.lit(c) for c in
            ["DE", "FR", "GB", "JP", "BR", "MX", "CA", "AU", "SG"]]),
            ((F.col("id") / 10).cast("int") % 9) + 1)
        ).otherwise(F.lit("US"))
    ).withColumn("amount_usd", F.col("id").cast("double") * 0.5)

    dim = spark.createDataFrame(
        [(c, c + "-name") for c in ["US", "DE", "FR", "GB", "JP", "BR", "MX", "CA", "AU", "SG"]],
        ["code", "country_name"]
    )

    # Disable broadcast чтобы получить shuffle и увидеть skew
    spark.conf.set("spark.sql.autoBroadcastJoinThreshold", "-1")

    print("=== Distribution check ===")
    fact.groupBy("country").count().orderBy(F.desc("count")).show()

    print("\n=== Naive join (with AQE skew handling) ===")
    j = fact.join(dim, fact.country == dim.code).agg(F.sum("amount_usd").alias("revenue"))
    j.explain()
    j.show()

    spark.stop()


if __name__ == "__main__":
    main()
