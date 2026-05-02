# Quiz — L04-05 High-cardinality anti-pattern

> Confidence до: __ / 5

> [!question] 1. Small files problem — почему медленно?
> [!success]- Ответ
> Каждый file = LIST/HEAD calls. 1M files в S3 = 1M API calls + minutes listings. HDFS NameNode runs out of memory.

> [!question] 2. Cardinality budget для partition?
> [!success]- Ответ
> 30–3650 partitions. Date по дням 1–10 лет — sweet spot. Больше = small files. Меньше = слабый pruning.

> [!question] 3. Lookup by customer_id без partition by customer_id?
> [!success]- Ответ
> Partition by date + sort by customer_id внутри. Parquet row-group statistics дадут pruning без 100k partitions.

> [!question] 4. Bucketing — что это?
> [!success]- Ответ
> Iceberg/Spark feature: `bucket(N, customer_id)` распределяет данные на fixed N=64/128 buckets. Hash distribution. Filter pushdown без cardinality blow-up.

> [!question] 5. Уже партиционировано по customer_id — как чинить?
> [!success]- Ответ
> Re-write: partition by date, sort by customer_id внутри. Iceberg `REWRITE TABLE` если уже на Iceberg. ADR с cost. One-time migration.

> [!question] 6. Симптомы high-cardinality partition?
> [!success]- Ответ
> Slow listing (S3 throttling), Spark medленнее partitioned vs single file, NameNode OOM, query latency dominated by metadata.

> Confidence после: __ / 5
