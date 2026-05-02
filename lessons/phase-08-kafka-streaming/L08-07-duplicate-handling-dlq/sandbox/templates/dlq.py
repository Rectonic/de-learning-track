"""L08-07 — DLQ pattern: route bad records to a separate Kafka topic.

Run:
    python templates/dlq.py

Bad record = invalid JSON, missing field, negative amount.
Good → silver Parquet. Bad → orders.dlq topic with original payload + error.
"""

from __future__ import annotations

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import DoubleType, LongType, StringType, StructType


def build_spark() -> SparkSession:
    return (
        SparkSession.builder.appName("retail360-dlq")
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

    parsed = (
        raw.selectExpr("CAST(value AS STRING) AS raw_value", "topic", "partition", "offset")
        .withColumn("data", F.from_json("raw_value", schema))
    )

    # Validation logic in pure SQL
    annotated = parsed.withColumn(
        "error",
        F.when(F.col("data").isNull(), F.lit("invalid_json"))
        .when(F.col("data.order_id").isNull(), F.lit("missing_order_id"))
        .when(F.col("data.amount") < 0, F.lit("negative_amount"))
        .otherwise(F.lit(None)),
    )

    good = annotated.where(F.col("error").isNull()).select("data.*")
    bad = annotated.where(F.col("error").isNotNull()).select(
        F.col("raw_value").alias("payload"),
        F.col("error"),
        F.col("topic").alias("source_topic"),
        F.col("partition").alias("source_partition"),
        F.col("offset").alias("source_offset"),
    )

    q_good = (
        good.writeStream.outputMode("append")
        .format("parquet")
        .option("path", "/tmp/retail360-spark/silver/orders/")
        .option("checkpointLocation", "/tmp/retail360-spark/checkpoints/dlq-good/")
        .trigger(processingTime="30 seconds")
        .start()
    )

    q_bad = (
        bad.selectExpr("CAST(NULL AS STRING) AS key", "to_json(struct(*)) AS value")
        .writeStream.outputMode("append")
        .format("kafka")
        .option("kafka.bootstrap.servers", "localhost:9092")
        .option("topic", "orders.dlq")
        .option("checkpointLocation", "/tmp/retail360-spark/checkpoints/dlq-bad/")
        .trigger(processingTime="30 seconds")
        .start()
    )

    spark.streams.awaitAnyTermination()


if __name__ == "__main__":
    main()
