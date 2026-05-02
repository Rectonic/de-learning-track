---
quiz_for: L09-04
---

# Quiz — L09-04

> [!question] 1. Что такое Glue Catalog и зачем он нужен Athena?
> Confidence: ___/5
>
> > [!success]- Ответ
> > Glue Catalog = managed Hive Metastore: хранит метаданные tables (schema, partitions, S3 paths, format). Athena сам данных не хранит — читает Catalog чтобы знать «где и как» файлы в S3, потом параллельно их сканирует. Тот же Catalog используют EMR, Redshift Spectrum, Lake Formation.

> [!question] 2. Чем partition projection отличается от Glue crawler?
> Confidence: ___/5
>
> > [!success]- Ответ
> > **Crawler** периодически сканирует S3 и регистрирует partitions в Catalog (медленно, платно, lag). **Partition projection** = декларативные параметры table: range, format, template path. Athena «вычисляет» partitions на лету, без crawler/MSCK REPAIR. Бесплатно и мгновенно.

> [!question] 3. Сколько стоит Athena query и как уменьшить?
> Confidence: ___/5
>
> > [!success]- Ответ
> > **$5 per TB scanned** (после Free Tier). Снижение:
> > 1. Partitions + WHERE по partition key.
> > 2. Parquet/ORC columnar формат.
> > 3. SELECT specific_cols вместо `*`.
> > 4. CTAS для промежуточных результатов.
> > 5. `approx_distinct` вместо `COUNT(DISTINCT)`.

> [!question] 4. Что делает `bytes_scanned_cutoff_per_query` в workgroup?
> Confidence: ___/5
>
> > [!success]- Ответ
> > Hard kill для query, который пытается scan'ить больше указанного объёма. 1 GB cap = защита от runaway queries (`SELECT *` без partition filter). Аналог query timeout, но по объёму. Должен быть в каждом workgroup.

> [!question] 5. Какой формат лучше для Athena: CSV, JSON, Parquet?
> Confidence: ___/5
>
> > [!success]- Ответ
> > **Parquet** (или ORC) — columnar. Athena читает только нужные колонки → 5–10x меньше scan vs row-oriented. Snappy compression standard. CSV/JSON — full row scan, дороже. Avro — neutral, для streaming. Lakehouse правило: Bronze=raw как есть, Silver+Gold=Parquet.

> [!question] 6. Что произойдёт, если table зарегистрирована, а Parquet файлы удалены из S3?
> Confidence: ___/5
>
> > [!success]- Ответ
> > Catalog ничего не знает — он держит метаданные. Athena query упадёт с ошибкой типа «file not found» при попытке прочитать. Решение: lifecycle policy + согласованное удаление через `DELETE FROM` (для Iceberg/Delta) или `MSCK REPAIR` после чистки. Catalog ≠ source of truth для содержимого.
