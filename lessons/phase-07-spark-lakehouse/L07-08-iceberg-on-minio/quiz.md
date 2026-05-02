# Quiz — L07-08 Iceberg на MinIO

> Confidence до: __ / 6

> [!question] 1. Три уровня metadata в Iceberg?
> [!success]- Ответ
> Snapshot → Manifest list → Manifest → Data files. Snapshot фиксирует "как выглядит таблица сейчас". Manifest list = список manifest'ов. Manifest = data files с min/max stats. Reader идёт сверху вниз и pruning'ует через stats.

> [!question] 2. Hidden partitioning vs Hive-style?
> [!success]- Ответ
> Hive: создаёшь колонку `order_date` руками, filter ДОЛЖЕН быть на ней. Iceberg: `PARTITIONED BY (days(order_ts))` — нет отдельной колонки, filter `WHERE order_ts >= ...` уже работает с pruning через partition transform.

> [!question] 3. MERGE INTO — зачем для CDC?
> [!success]- Ответ
> Атомарный upsert: WHEN MATCHED → UPDATE, WHEN NOT MATCHED → INSERT. Snapshot isolation: concurrent readers не видят промежуточное состояние. Plain Parquet требует overwrite партиции = race conditions.

> [!question] 4. Schema evolution в Iceberg — что бесплатно?
> [!success]- Ответ
> ADD COLUMN, DROP COLUMN, RENAME COLUMN — без миграции data files. Iceberg хранит column IDs, не имена. Старые snapshot читают старую schema, новые — новую.

> [!question] 5. Time travel — синтаксис и use cases?
> [!success]- Ответ
> `SELECT ... TIMESTAMP AS OF '...'` или `VERSION AS OF snapshot_id`. Use cases: debug ("когда метрика сломалась"), rollback после bad commit, аудит ("какие строки я изменил вчера").

> [!question] 6. Compaction в Iceberg?
> [!success]- Ответ
> `CALL system.rewrite_data_files(table=>'...', strategy=>'binpack', options=>map('target-file-size-bytes', ...))`. Атомарно, новый snapshot. Можно запускать по cron'у каждую ночь на горячих партициях.

> Confidence после: __ / 6
