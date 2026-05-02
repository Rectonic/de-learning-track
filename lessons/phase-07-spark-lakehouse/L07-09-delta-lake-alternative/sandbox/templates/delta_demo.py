"""L07-09 — Delta Lake demo.

Run:
    pip install pyspark==3.5.0
    python templates/delta_demo.py

Steps:
    1. Build SparkSession with Delta extensions (local filesystem warehouse).
    2. Create Delta table partitioned by country.
    3. Insert + MERGE corrections.
    4. Enable Change Data Feed → table_changes(...).
    5. OPTIMIZE ZORDER BY user_id.
    6. VACUUM (with RETAIN 0 для демо — в prod минимум 168h!).
"""

from __future__ import annotations

from pathlib import Path

from pyspark.sql import SparkSession

WAREHOUSE = Path("/tmp/retail360-spark/delta-lab")
TABLE_PATH = WAREHOUSE / "orders"

DELTA_VERSION = "3.1.0"


def build_spark() -> SparkSession:
    return (
        SparkSession.builder.appName("delta-demo")
        .master("local[*]")
        .config("spark.jars.packages", f"io.delta:delta-spark_2.12:{DELTA_VERSION}")
        .config(
            "spark.sql.extensions",
            "io.delta.sql.DeltaSparkSessionExtension",
        )
        .config(
            "spark.sql.catalog.spark_catalog",
            "org.apache.spark.sql.delta.catalog.DeltaCatalog",
        )
        .config("spark.databricks.delta.retentionDurationCheck.enabled", "false")
        .getOrCreate()
    )


def main() -> None:
    WAREHOUSE.mkdir(parents=True, exist_ok=True)
    spark = build_spark()
    try:
        spark.sql(f"DROP TABLE IF EXISTS retail_orders")
        spark.sql(
            f"""
            CREATE TABLE retail_orders (
                order_id STRING, user_id STRING, amount DOUBLE,
                order_ts TIMESTAMP, country STRING
            ) USING DELTA
            PARTITIONED BY (country)
            LOCATION '{TABLE_PATH}'
            """
        )

        # version 1
        spark.sql(
            """
            INSERT INTO retail_orders VALUES
                ('o1','u1',10.0,TIMESTAMP'2026-04-15 10:00:00','US'),
                ('o2','u2',20.0,TIMESTAMP'2026-04-15 11:00:00','DE'),
                ('o3','u3',30.0,TIMESTAMP'2026-04-16 09:00:00','US')
            """
        )

        # version 2 — MERGE
        spark.sql(
            """
            CREATE OR REPLACE TEMP VIEW updates AS
            SELECT 'o2' AS order_id, 'u2' AS user_id, 22.5 AS amount,
                   TIMESTAMP '2026-04-15 11:00:00' AS order_ts, 'DE' AS country
            UNION ALL SELECT 'o4','u4',40.0,TIMESTAMP'2026-04-16 13:00:00','FR'
            """
        )
        spark.sql(
            """
            MERGE INTO retail_orders AS t
            USING updates AS s
            ON t.order_id = s.order_id
            WHEN MATCHED THEN UPDATE SET t.amount = s.amount
            WHEN NOT MATCHED THEN INSERT *
            """
        )

        # enable CDF (version 3 — metadata change)
        spark.sql(
            "ALTER TABLE retail_orders SET TBLPROPERTIES (delta.enableChangeDataFeed = true)"
        )

        # version 4 — еще insert чтобы CDF поймал
        spark.sql(
            "INSERT INTO retail_orders VALUES ('o5','u5',50.0,TIMESTAMP'2026-04-17 09:00:00','US')"
        )

        print("\n== history ==")
        spark.sql("DESCRIBE HISTORY retail_orders").show(truncate=False)

        print("\n== change feed (v3 -> v4) ==")
        spark.sql(
            "SELECT * FROM table_changes('retail_orders', 3, 4) ORDER BY _commit_version"
        ).show(truncate=False)

        print("\n== optimize + zorder ==")
        spark.sql("OPTIMIZE retail_orders ZORDER BY (user_id)")

        print("\n== current state ==")
        spark.sql("SELECT * FROM retail_orders ORDER BY order_id").show(truncate=False)

        print("\n== time travel to version 1 ==")
        spark.sql("SELECT * FROM retail_orders VERSION AS OF 1 ORDER BY order_id").show(
            truncate=False
        )

        print("\n== _delta_log files ==")
        log_dir = TABLE_PATH / "_delta_log"
        if log_dir.exists():
            for p in sorted(log_dir.iterdir()):
                print(f"  {p.name}  ({p.stat().st_size} bytes)")
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
