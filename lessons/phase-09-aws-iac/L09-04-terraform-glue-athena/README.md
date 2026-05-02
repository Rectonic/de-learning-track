---
lesson_code: L09-04
phase: 9
order: 4
title: Terraform — Glue Catalog + Athena workgroup
duration_hours: 2.5
prerequisites: [L09-03, L04-04]
project: P12
artifacts: [glue.tf, athena.tf, sample-query.sql]
tags: [terraform, glue, athena, iac, aws, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> AWS Glue Catalog = Hive Metastore для AWS (Athena, EMR, Redshift Spectrum, Lake Formation). Athena = serverless Presto/Trino over S3 — pay-per-query. Вместе: SQL-доступ к S3 lakehouse без серверов. Этот урок — как полностью описать catalog + Athena workgroup в Terraform, без click-ops.

## Outcomes

После урока ты можешь:
1. Создать Glue Database и Glue Table через Terraform.
2. Зарегистрировать external table над Parquet partitions.
3. Создать Athena workgroup с budget cap и result S3 location.
4. Понимать модель cost (`$5/TB scanned`) и как её снизить (партиции, columnar, projection).
5. Запустить SQL-запрос через `aws athena start-query-execution`.

## Prerequisites

- [[L09-03-terraform-s3-basics|L09-03]] — Terraform basics + S3.
- [[L04-04-partitioning-by-date|L04-04]] — Hive-style партиционирование.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 9.
- `02_PROJECT_CATALOG.md` → P6 lakehouse + P12 IaC.

## Концепт

> [!abstract] Mental model
> **Glue Catalog** хранит метаданные: схемы tables, partitions, S3 paths. **Athena** читает Catalog → знает где и как файлы в S3 → выполняет SQL. Athena **не** хранит данные. Cost = $5/TB scanned. Партиции + Parquet + projection снижают scan в 10–100x. Workgroup = квота + budget + изоляция результатов.

### Glue Catalog в Terraform

```hcl
resource "aws_glue_catalog_database" "retail360" {
  name        = "retail360"
  description = "Retail 360 medallion catalog"
}

resource "aws_glue_catalog_table" "orders_silver" {
  name          = "orders_silver"
  database_name = aws_glue_catalog_database.retail360.name
  table_type    = "EXTERNAL_TABLE"

  parameters = {
    EXTERNAL              = "TRUE"
    "parquet.compression" = "SNAPPY"
    classification        = "parquet"
  }

  partition_keys {
    name = "order_date"
    type = "date"
  }

  storage_descriptor {
    location      = "s3://${var.silver_bucket}/orders/"
    input_format  = "org.apache.hadoop.hive.ql.io.parquet.MapredParquetInputFormat"
    output_format = "org.apache.hadoop.hive.ql.io.parquet.MapredParquetOutputFormat"

    ser_de_info {
      serialization_library = "org.apache.hadoop.hive.ql.io.parquet.serde.ParquetHiveSerDe"
    }

    columns { name = "order_id"  type = "string" }
    columns { name = "user_id"   type = "string" }
    columns { name = "country"   type = "string" }
    columns { name = "amount"    type = "double" }
    columns { name = "ts"        type = "bigint" }
  }
}
```

### Partition projection (без crawler!)

Crawlers платны и медленны. **Partition projection** = декларативные правила, как partitions параметризованы. Athena сама выводит без MSCK REPAIR.

```hcl
resource "aws_glue_catalog_table" "orders_silver" {
  # ... базовые поля выше ...

  parameters = merge(
    {
      EXTERNAL = "TRUE"
      classification = "parquet"
    },
    {
      "projection.enabled"           = "true"
      "projection.order_date.type"   = "date"
      "projection.order_date.range"  = "2025-01-01,NOW"
      "projection.order_date.format" = "yyyy-MM-dd"
      "projection.order_date.interval" = "1"
      "projection.order_date.interval.unit" = "DAYS"
      "storage.location.template"    = "s3://${var.silver_bucket}/orders/order_date=$${order_date}/"
    }
  )
}
```

### Athena Workgroup

```hcl
resource "aws_athena_workgroup" "retail360" {
  name = "retail360-dev"

  configuration {
    enforce_workgroup_configuration    = true
    publish_cloudwatch_metrics_enabled = true
    bytes_scanned_cutoff_per_query     = 1073741824   # 1 GB cap per query

    result_configuration {
      output_location = "s3://${var.results_bucket}/athena-results/"
      encryption_configuration { encryption_option = "SSE_S3" }
    }
  }

  tags = { Project = "retail360" }
}
```

`bytes_scanned_cutoff_per_query` — hard kill для запросов >1GB. Защита от случайного `SELECT * FROM huge_table`.

### SQL: первый запрос

```sql
SELECT order_date,
       country,
       COUNT(*)        AS orders,
       SUM(amount)     AS gmv
FROM   retail360.orders_silver
WHERE  order_date BETWEEN DATE '2026-04-01' AND DATE '2026-04-07'
  AND  country = 'US'
GROUP  BY order_date, country
ORDER  BY order_date;
```

Партиции в `WHERE` → Athena scan'ит только нужные `order_date=YYYY-MM-DD/` префиксы. Стоимость = (sum of partition file sizes) × $5/TB.

### Cost optimisation checklist

1. **Партиции** — `WHERE order_date = '...'` обязательно.
2. **Parquet/ORC** — columnar, читаются только нужные колонки.
3. **CTAS / INSERT INTO**: материализуй промежуточные результаты вместо повторных join'ов.
4. **`SELECT specific_columns`** вместо `SELECT *`.
5. **Workgroup quota** — defense in depth.
6. **`approx_distinct`** вместо `COUNT(DISTINCT)`.

### LocalStack note

Athena в LocalStack Community — partial. SELECT по простым Parquet работает, сложные DDL/CTAS могут не работать. Для финального теста — real Athena ($0 если scan <Free Tier на старте).

## Шаги

1. Подготовь Parquet данные в S3 (из L07-08 Iceberg или L04-04 partition lab).
2. `terraform apply` — создаст Glue DB + table + Athena WG.
3. Запусти `aws athena start-query-execution` через CLI.
4. Получи `QueryExecutionId` → `aws athena get-query-results`.
5. Проверь cost / scan size в Console (`Athena → Recent queries`).

## Interactive scenario

> [!warning] Ситуация
> Аналитик жалуется: «Один SELECT за месяц данных стоит $4. Это 800 GB scanned, хотя файлов в bucket'е 80 GB». Что не так?

> [!success]- Разбор
> 1. **Партиции не используются** в `WHERE` (full scan). Проверь partition keys.
> 2. **Файлы не Parquet** — JSON/CSV. Конверсия даёт ~10x экономии.
> 3. **`SELECT *`** заставляет читать все колонки даже из Parquet.
> 4. **Дубли в bucket'е** — старые runs не удалены, scan читает их же. Lifecycle (L09-07) + `MSCK REPAIR` лимитирует.
> Решение: партиционирование по `order_date`, конверсия в Parquet+Snappy, refactor query.

## AI prompts

> [!example] Catalog DDL helper
> "Сгенерируй Terraform `aws_glue_catalog_table` с partition projection для S3 path `s3://retail360-silver/orders/order_date=YYYY-MM-DD/`. Schema: order_id, user_id, country, amount, ts. Range — последний год."

> [!example] Cost diagnostics
> "У меня Athena query сканирует 500GB вместо ожидаемых 50GB. Дай чек-лист из 8 пунктов: что проверить (partitions, predicate pushdown, file format, file count, etc)."

## Quiz

См. [[quiz]] — 6 вопросов.

## Anki

См. [[anki|anki.csv]] — 6 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
infra/terraform/envs/dev/glue.tf
infra/terraform/envs/dev/athena.tf
infra/terraform/envs/dev/variables.tf
sql/athena/orders_daily_summary.sql
```

## Exit criteria

- [ ] `terraform apply` создаёт DB + 1 table + 1 workgroup без ошибок.
- [ ] `aws athena start-query-execution` выполняется успешно с workgroup.
- [ ] Запрос возвращает данные за выбранный partition.
- [ ] Console показывает scan size = размеру partition'а, а не всего bucket'а.
- [ ] Понимаешь, чем partition projection отличается от crawler.

## Spaced repetition

- D1: повторить 5 правил cost optimisation.
- D7: добавить вторую таблицу `orders_gold` с другой схемой.
- D30: написать CTAS для daily aggregation.
