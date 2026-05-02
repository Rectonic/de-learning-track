# Quiz — L07-07 Small files compaction

> Confidence до: __ / 5

> [!question] 1. Какие признаки small-files problem?
> [!success]- Ответ
> avg file size << 64MB; тысячи файлов в одной партиции; Spark UI показывает thousands of tasks по <1MB; S3 list operations доминируют в profile.

> [!question] 2. Целевой размер файла для batch?
> [!success]- Ответ
> 128MB – 1GB. Меньше = small files. Больше 2GB → плохо для broadcast, для AQE coalesce, для recovery после failure. Streaming sinks: 64–256MB.

> [!question] 3. Idempotent compaction — как написать?
> [!success]- Ответ
> Прочитай партицию → `repartition(target_files)` где target = rows / 1M → `write.mode("overwrite").parquet(same_path)`. Повтор без изменений. В production — partitionOverwriteMode=dynamic.

> [!question] 4. Compaction в Iceberg/Delta?
> [!success]- Ответ
> Iceberg: `CALL system.rewrite_data_files(...)`. Delta: `OPTIMIZE table WHERE ...`. Один SQL вместо ручного Spark job. MVCC гарантирует atomic operation.

> [!question] 5. Streaming-side fix для small files?
> [!success]- Ответ
> 1) Увеличь `trigger(processingTime=...)` — пиши реже. 2) Используй `foreachBatch` для batched writes. 3) Migrate sink на Iceberg/Delta с auto-compaction.

> Confidence после: __ / 5
