"""L07-08 — Iceberg on MinIO demo.

Prereq:
    docker compose -f _shared/docker-compose-base.yml up -d minio

Run:
    pip install pyspark==3.5.0
    python templates/iceberg_demo.py

Steps:
    1. Build SparkSession with Iceberg + S3A configs.
    2. Create namespace + table partitioned by days(order_ts) + country.
    3. Insert initial batch.
    4. MERGE corrections (snapshot 2).
    5. ADD COLUMN payment_method (snapshot 3).
    6. Show snapshots history + time travel.
"""

from __future__ import annotations

from pyspark.sql import SparkSession

WAREHOUSE = "s3a://retail360/iceberg"
S3_ENDPOINT = "http://localhost:9000"
S3_ACCESS = "minio"
S3_SECRET = "minio12345"

ICEBERG_VERSION = "1.5.0"
HADOOP_AWS_VERSION = "3.3.4"


def build_spark() -> SparkSession:
    return (
        SparkSession.builder.appName("iceberg-demo")
        .master("local[*]")
        .config(
            "spark.jars.packages",
            f"org.apache.iceberg:iceberg-spark-runtime-3.5_2.12:{ICEBERG_VERSION},"
            f"org.apache.hadoop:hadoop-aws:{HADOOP_AWS_VERSION}",
        )
        .config(
            "spark.sql.extensions",
            "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions",
        )
        .config("spark.sql.catalog.local", "org.apache.iceberg.spark.SparkCatalog")
        .config("spark.sql.catalog.local.type", "hadoop")
        .config("spark.sql.catalog.local.warehouse", WAREHOUSE)
        .config("spark.hadoop.fs.s3a.endpoint", S3_ENDPOINT)
        .config("spark.hadoop.fs.s3a.access.key", S3_ACCESS)
        .config("spark.hadoop.fs.s3a.secret.key", S3_SECRET)
        .config("spark.hadoop.fs.s3a.path.style.access", "true")
        .config("spark.hadoop.fs.s3a.connection.ssl.enabled", "false")
        .getOrCreate()
    )


def main() -> None:
    spark = build_spark()
    try:
        spark.sql("CREATE NAMESPACE IF NOT EXISTS local.retail")
        spark.sql("DROP TABLE IF EXISTS local.retail.orders")

        spark.sql(
            """
            CREATE TABLE local.retail.orders (
                order_id  STRING,
                user_id   STRING,
                amount    DOUBLE,
                order_ts  TIMESTAMP,
                country   STRING
            ) USING iceberg
            PARTITIONED BY (days(order_ts), country)
            """
        )

        # snapshot 1
        spark.sql(
            """
            INSERT INTO local.retail.orders VALUES
                ('o1', 'u1', 10.0, TIMESTAMP '2026-04-15 10:00:00', 'US'),
                ('o2', 'u2', 20.0, TIMESTAMP '2026-04-15 11:00:00', 'DE'),
                ('o3', 'u3', 30.0, TIMESTAMP '2026-04-16 09:00:00', 'US')
            """
        )

        # snapshot 2 — correction o2
        spark.sql(
            """
            CREATE OR REPLACE TEMP VIEW updates AS
            SELECT 'o2' AS order_id, 'u2' AS user_id, 22.5 AS amount,
                   TIMESTAMP '2026-04-15 11:00:00' AS order_ts, 'DE' AS country
            UNION ALL
            SELECT 'o4', 'u4', 40.0, TIMESTAMP '2026-04-16 13:00:00', 'FR'
            """
        )
        spark.sql(
            """
            MERGE INTO local.retail.orders AS t
            USING updates AS s
            ON t.order_id = s.order_id
            WHEN MATCHED THEN UPDATE SET t.amount = s.amount
            WHEN NOT MATCHED THEN INSERT *
            """
        )

        # snapshot 3 — schema evolution
        spark.sql("ALTER TABLE local.retail.orders ADD COLUMN payment_method STRING")
        spark.sql(
            """
            INSERT INTO local.retail.orders VALUES
                ('o5', 'u5', 50.0, TIMESTAMP '2026-04-17 09:00:00', 'US', 'card')
            """
        )

        print("\n== history ==")
        spark.sql("SELECT * FROM local.retail.orders.history").show(truncate=False)

        print("\n== snapshots ==")
        spark.sql(
            "SELECT snapshot_id, parent_id, operation, summary FROM local.retail.orders.snapshots"
        ).show(truncate=False)

        print("\n== current data ==")
        spark.sql("SELECT * FROM local.retail.orders ORDER BY order_id").show(truncate=False)

        # time travel: первый snapshot
        first = spark.sql(
            "SELECT snapshot_id FROM local.retail.orders.history ORDER BY made_current_at LIMIT 1"
        ).collect()[0]["snapshot_id"]
        print(f"\n== time travel to first snapshot {first} ==")
        spark.sql(
            f"SELECT * FROM local.retail.orders VERSION AS OF {first} ORDER BY order_id"
        ).show(truncate=False)
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
