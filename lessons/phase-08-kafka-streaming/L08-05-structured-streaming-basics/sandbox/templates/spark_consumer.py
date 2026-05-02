"""L08-05 — Spark Structured Streaming reading from Kafka.

Run:
    pip install pyspark==3.5.0
    python templates/spark_consumer.py

Sources:
    Kafka topic 'orders.events' (JSON value).
Sinks:
    1) Console (every 5 sec) — country totals.
    2) Parquet append → /tmp/retail360-spark/silver/orders/.
"""

from __future__ import annotations

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import DoubleType, LongType, StringType, StructType


def build_spark() -> SparkSession:
    return (
        SparkSession.builder.appName("retail360-stream-basics")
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
        raw.selectExpr("CAST(value AS STRING) AS json", "timestamp AS kafka_ts")
        .select(F.from_json("json", schema).alias("data"), "kafka_ts")
        .select("data.*", "kafka_ts")
    )

    country_totals = orders.groupBy("country").agg(
        F.sum("amount").alias("total"),
        F.count(F.lit(1)).alias("orders"),
    )

    q_console = (
        country_totals.writeStream.outputMode("complete")
        .format("console")
        .option("truncate", False)
        .trigger(processingTime="5 seconds")
        .start()
    )

    q_parquet = (
        orders.writeStream.outputMode("append")
        .format("parquet")
        .option("path", "/tmp/retail360-spark/silver/orders/")
        .option("checkpointLocation", "/tmp/retail360-spark/checkpoints/orders/")
        .trigger(processingTime="30 seconds")
        .start()
    )

    spark.streams.awaitAnyTermination()


if __name__ == "__main__":
    main()
