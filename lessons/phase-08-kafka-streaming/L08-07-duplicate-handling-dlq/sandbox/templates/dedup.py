"""L08-07 — Spark Structured Streaming dedup with watermark."""

from __future__ import annotations

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import DoubleType, LongType, StringType, StructType


def build_spark() -> SparkSession:
    return (
        SparkSession.builder.appName("retail360-dedup")
        .master("local[*]")
        .config(
            "spark.jars.packages",
            "org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0",
        )
        .getOrCreate()
    )


def main() -> None:
    spark = build_spark()
    spark.sparkContext.setLogLevel("WARN")

    schema = (
        StructType()
        .add("order_id", StringType())
        .add("user_id", StringType())
        .add("country", StringType())
        .add("amount", DoubleType())
        .add("ts", LongType())
    )

    raw = (
        spark.readStream.format("kafka")
        .option("kafka.bootstrap.servers", "localhost:9092")
        .option("subscribe", "orders.events")
        .option("startingOffsets", "earliest")
        .load()
    )

    orders = (
        raw.selectExpr("CAST(value AS STRING) AS json")
        .select(F.from_json("json", schema).alias("data"))
        .select("data.*")
        .withColumn("event_ts", (F.col("ts") / 1000).cast("timestamp"))
    )

    deduped = orders.withWatermark("event_ts", "1 hour").dropDuplicates(["order_id"])

    q = (
        deduped.writeStream.outputMode("append")
        .format("parquet")
        .option("path", "/tmp/retail360-spark/silver/orders-deduped/")
        .option("checkpointLocation", "/tmp/retail360-spark/checkpoints/dedup/")
        .trigger(processingTime="30 seconds")
        .start()
    )
    q.awaitTermination()


if __name__ == "__main__":
    main()
