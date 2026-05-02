# Quiz — L04-06 Backfill & idempotent overwrite

> Confidence до: __ / 5

> [!question] 1. Idempotent overwrite by partition — что значит?
> [!success]- Ответ
> Re-run job N раз → identical result. Только matching партиции переписываются. Соседние не trogают. Backfill safe.

> [!question] 2. Pyarrow `existing_data_behavior` — варианты?
> [!success]- Ответ
> `error` (default), `overwrite_or_ignore`, `delete_matching`. Для backfill — `delete_matching`: удаляет partitions из new_data перед write.

> [!question] 3. Spark static vs dynamic partition overwrite?
> [!success]- Ответ
> Static (default): удаляет ВСЁ под path → new write. Опасно. Dynamic: удаляет только партиции в DataFrame. Set `spark.sql.sources.partitionOverwriteMode=dynamic`.

> [!question] 4. Backfill runbook — обязательные секции?
> [!success]- Ответ
> Trigger (зачем), Steps (numbered), Validation (что проверить после), Rollback (как откатить).

> [!question] 5. Защита от accidental full overwrite?
> [!success]- Ответ
> S3 versioning enabled, snapshot перед backfill в archive bucket, dynamic mode по умолчанию, dry-run flag в CLI.

> [!question] 6. После backfill — что валидировать?
> [!success]- Ответ
> Row count в expected range, sum aggregate match (если known), schema unchanged, downstream tests green, manifest manifest match новый run_id.

> Confidence после: __ / 5
