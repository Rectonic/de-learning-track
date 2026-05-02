---
lesson_code: L07-07
phase: 7
order: 7
title: Small files compaction
duration_hours: 1.5
prerequisites: [L07-05]
project: P7
artifacts: [compact_files.py]
tags: [spark, compaction, small-files, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Streaming jobs и неосторожный Spark пишут тысячи мелких файлов (5–50 KB). Reader тратит больше времени на listFiles и open() чем на actual чтение. Compaction = периодически переписать партиции в один файл нужного размера. Без compaction lakehouse деградирует за месяцы.

## Outcomes

После урока ты можешь:
1. Распознать small-files problem (avg file size << 64MB).
2. Запустить ручной compaction job через `repartition()` + overwrite.
3. Знать target file size: 128MB–1GB для batch, 64–256MB для streaming.
4. Понимать, что table formats (Iceberg/Delta) дают `OPTIMIZE`/`compaction` из коробки.

## Prerequisites

- [[L07-05-repartition-vs-coalesce|L07-05]] — file sizing основы.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 7.

## Концепт

> [!abstract] Mental model
> Каждый файл = open() + close() + metadata read. 1000 файлов по 1MB ~= 100x slower чем 1 файл 1GB. Spark scheduler планирует task per file split (по умолчанию). Слишком мелкие файлы = слишком много tasks = scheduler overhead доминирует.

### Признаки problem'ы

- avg file size в партиции < 64MB.
- `ls bronze/orders/order_date=2026-04-15/ | wc -l` → 500+ файлов в одной партиции.
- Spark UI: тысячи tasks но каждая reads <1MB.
- S3 list operations доминируют в profile.

### Compaction job (idempotent overwrite)

```python
from pyspark.sql import functions as F

target_partition = "order_date=2026-04-15"
src = f"bronze/orders/{target_partition}"

df = spark.read.parquet(src)
target_files = max(1, df.count() // 1_000_000)  # ~1M rows per file

(df.repartition(target_files)
   .write.mode("overwrite")
   .parquet(src))
```

Подход: читаем партицию → repartition в N балансированных частей → overwrite той же партиции. Idempotent: повтор не меняет результат.

> [!warning] Atomic overwrite
> Partition overwrite в Spark не atomic. Между delete и write есть окно, когда reader видит пустую партицию. В production используй `spark.sql.sources.partitionOverwriteMode=dynamic` или table format с MVCC (Iceberg, Delta).

### Target file size

| Storage | Target |
| --- | --- |
| HDFS / object store batch | 128MB – 1GB |
| Streaming sink | 64MB – 256MB |
| Iceberg/Delta `OPTIMIZE` | 512MB default |

Слишком большие (>2GB) → плохо для broadcast, для AQE coalesce, для resume после failure.

### Через table format (preview L07-08, L07-09)

```sql
-- Iceberg
CALL system.rewrite_data_files('retail.orders', strategy => 'binpack',
    options => map('target-file-size-bytes', '536870912'));

-- Delta
OPTIMIZE retail.orders WHERE order_date = '2026-04-15';
```

Один SQL вместо ручного Spark job.

## Шаги

1. Запусти `templates/compact_files.py` — генерит партицию из 200 мелких файлов, измеряет read time.
2. Запусти compaction → партиция переписана в 4 файла.
3. Сравни read time до/после.
4. Изучи size distribution в Spark UI.

## Interactive scenario

> [!warning] Ситуация
> Streaming job пишет в `bronze/events/` каждые 30 сек. За месяц набралось 2.5M файлов средним размером 8KB. Daily batch job по этому пути падает с OOM на driver — listFiles не помещается.

> [!success]- Разбор
> 1) **Hotfix:** запусти compaction job на partition'ах старше 24h (свежие пусть остаются мелкими — streaming пишет туда).
> 2) **Долгосрочно:** перейди на table format (Iceberg `flink-streaming-sink` или Delta auto-optimize). Они хранят метаданные о файлах в manifest, listFiles больше не нужен.
> 3) **Streaming-side:** увеличь `trigger(processingTime=...)` или используй `foreachBatch` для batched writes — пиши раз в 5 мин вместо 30 сек.

## AI prompts

> [!example] Compaction audit prompt
> "Вот ls партиции `[paste]`. Размеры файлов: `[paste]`. Спроси: 1) есть ли small-files problem (avg < 64MB). 2) target file count (rows count / 1M). 3) compaction script. 4) Iceberg/Delta migration ROI."

## Quiz

См. [[quiz]] — 5 вопросов.

## Anki

См. [[anki|anki.csv]] — 5 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
spark/jobs/compact_files.py
```

## Exit criteria

- [ ] Можешь распознать small-files problem по avg file size.
- [ ] Знаешь target sizing (128MB–1GB batch).
- [ ] Понимаешь, почему table formats упрощают compaction.

## Spaced repetition

- D1: повторить target sizes.
- D7: проверить production paths — нет ли small files.
- D30: оценить ROI миграции на Iceberg/Delta.
