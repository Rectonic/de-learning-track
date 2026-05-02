"""L08-06 — Spark Structured Streaming with watermark + tumbling window.

Run:
    python templates/windowed_agg.py

Input: Kafka topic 'orders.events' с event_ts (epoch millis) в payload.
Output: 5-min tumbling window aggregations per country.
Watermark: 10 minutes — events опоздавшие более чем на 10 min дроппятся.
"""

from __future__ import annotations

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import DoubleType, LongType, StringType, StructType


def build_spark() -> SparkSession:
    return (
        SparkSession.builder.appName("retail360-stream-windows")
        .master("local[*]")
        .config(
            "spark.jars.packages",
            "org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0",
        )
        .config("spark.sql.shuffle.partitions", "4")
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
        .add("ts", LongType())  # event_time in epoch millis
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

    windowed = (
        orders.withWatermark("event_ts", "10 minutes")
        .groupBy(F.window("event_ts", "5 minutes"), F.col("country"))
        .agg(F.sum("amount").alias("total"), F.count(F.lit(1)).alias("orders"))
        .select(
            F.col("window.start").alias("window_start"),
            F.col("window.end").alias("window_end"),
            "country",
            "total",
            "orders",
        )
    )

    q = (
        windowed.writeStream.outputMode("append")
        .format("console")
        .option("truncate", False)
        .trigger(processingTime="20 seconds")
        .start()
    )
    q.awaitTermination()


if __name__ == "__main__":
    main()
