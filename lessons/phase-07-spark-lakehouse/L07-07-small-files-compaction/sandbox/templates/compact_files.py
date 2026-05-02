"""L07-07 — small files compaction lab.

Steps:
  1. Generate one partition with ~200 small files (forced via repartition(200)).
  2. Read и измерь время + count of files.
  3. Compaction: read → repartition(4) → overwrite.
  4. Re-measure: total bytes equal, file count = 4.
"""

from __future__ import annotations

import time
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

OUTPUT = Path("/tmp/retail360-spark/compaction-lab")
PARTITION = OUTPUT / "events" / "event_date=2026-04-15"


def build_spark() -> SparkSession:
    return (
        SparkSession.builder.appName("retail360-compaction")
        .master("local[*]")
        .config("spark.sql.shuffle.partitions", "8")
        .getOrCreate()
    )


def generate_small_files(spark: SparkSession, num_files: int = 200, rows: int = 200_000) -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    df = (
        spark.range(0, rows)
        .withColumn("event_id", F.concat(F.lit("evt_"), F.col("id").cast("string")))
        .withColumn("user_id", (F.col("id") % 5000).cast("int"))
        .withColumn("amount", (F.col("id") % 1000) + 10.0)
        .drop("id")
    )
    (df.repartition(num_files).write.mode("overwrite").parquet(str(PARTITION)))


def list_files() -> list[Path]:
    return sorted(p for p in PARTITION.glob("*.parquet"))


def measure_read(spark: SparkSession, label: str) -> None:
    t0 = time.perf_counter()
    n = spark.read.parquet(str(PARTITION)).count()
    dt = time.perf_counter() - t0
    files = list_files()
    avg_kb = sum(p.stat().st_size for p in files) / max(1, len(files)) / 1024
    print(f"[{label}] rows={n}, files={len(files)}, avg_kb={avg_kb:.1f}, read_seconds={dt:.2f}")


def compact(spark: SparkSession, target_files: int = 4) -> None:
    df = spark.read.parquet(str(PARTITION))
    (df.repartition(target_files).write.mode("overwrite").parquet(str(PARTITION)))


def main() -> None:
    spark = build_spark()
    try:
        print("== Generating 200 small files ==")
        generate_small_files(spark)
        measure_read(spark, "BEFORE compaction")

        print("\n== Compacting → 4 files ==")
        compact(spark, target_files=4)
        measure_read(spark, "AFTER compaction")
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
