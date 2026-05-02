"""Coalesce vs repartition baseline."""

from __future__ import annotations

from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql import functions as F


ROOT = Path("/tmp/retail360-spark/coalesce-lab")


def build_spark() -> SparkSession:
    return (
        SparkSession.builder
        .appName("coalesce-lab")
        .master("local[*]")
        .config("spark.sql.shuffle.partitions", "32")
        .getOrCreate()
    )


def main() -> None:
    spark = build_spark()
    df = spark.range(1_000_000).withColumn(
        "country", F.when(F.col("id") % 3 == 0, "US").when(F.col("id") % 3 == 1, "DE").otherwise("FR")
    ).withColumn("amount", F.col("id") * 0.5)

    # 1. Default — каждый shuffle.partition (32) → 32 файла
    out1 = ROOT / "default"
    df.write.mode("overwrite").parquet(str(out1))

    # 2. coalesce(4) — без shuffle, 4 файла, может unbalanced
    out2 = ROOT / "coalesce-4"
    df.coalesce(4).write.mode("overwrite").parquet(str(out2))

    # 3. repartition(4) — shuffle, 4 balanced файла
    out3 = ROOT / "repartition-4"
    df.repartition(4).write.mode("overwrite").parquet(str(out3))

    # 4. repartition by country + partitionBy(country)
    out4 = ROOT / "by-country"
    (df.repartition("country")
     .write.mode("overwrite").partitionBy("country").parquet(str(out4)))

    print("\nfile listing:")
    for d in [out1, out2, out3, out4]:
        files = list(Path(d).rglob("*.parquet"))
        sizes = sum(f.stat().st_size for f in files) / 1024 / 1024
        print(f"  {d.name:20} files={len(files):3d} total={sizes:7.2f} MB")

    spark.stop()


if __name__ == "__main__":
    main()
