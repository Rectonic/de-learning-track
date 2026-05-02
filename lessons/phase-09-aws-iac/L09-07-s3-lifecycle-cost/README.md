---
lesson_code: L09-07
phase: 9
order: 7
title: S3 lifecycle, Intelligent-Tiering, cost defense
duration_hours: 1.5
prerequisites: [L09-03]
project: P12
artifacts: [lifecycle.tf, cost-estimate.md]
tags: [s3, cost, lifecycle, terraform, aws, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> S3 Standard для cold raw zone = $23/TB/мес. Glacier Instant Retrieval — $4/TB. Glacier Deep Archive — $1/TB. Один lifecycle rule может сэкономить 95% storage cost. Этот урок — как описать тiering правильно для медальон-архитектуры (raw → silver → gold) и не переплачивать за то, что трогаем раз в год.

## Outcomes

После урока ты можешь:
1. Описать `aws_s3_bucket_lifecycle_configuration` для возрастной миграции.
2. Различить storage classes: Standard, IA, OneZone-IA, Glacier IR/Flexible/Deep, Intelligent-Tiering.
3. Очищать incomplete multipart uploads (тихий cost killer).
4. Версионирование + expiration noncurrent versions (защита от cost-spike).
5. Прикинуть monthly cost из объёма + access pattern.

## Prerequisites

- [[L09-03-terraform-s3-basics|L09-03]].

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 9.
- `02_PROJECT_CATALOG.md` → P6 lakehouse + P12.

## Концепт

> [!abstract] Mental model
> S3 объект имеет storage class + transitions по возрасту. Каждый класс — компромис latency × retrieval-cost × storage-cost. Lifecycle rule — декларация: «через 30 дней → IA, через 90 → Glacier IR, через 365 → Deep Archive, через 7 лет → удалить». Версионирование + noncurrent expiration — защита от тихого роста cost'а из-за каждого MERGE/UPDATE в Iceberg.

### Storage classes

| Class | Storage $/GB/мес | Retrieval cost | Min storage | Use case |
|---|---|---|---|---|
| Standard | $0.023 | бесплатно | — | hot, < 30 дней |
| Intelligent-Tiering | $0.023 + monitoring fee | бесплатно | — | unknown access pattern |
| Standard-IA | $0.0125 | $0.01/GB | 30 дней | warm, > 30d |
| OneZone-IA | $0.01 | $0.01/GB | 30 дней | reproducible, single-AZ |
| Glacier IR | $0.004 | $0.03/GB | 90 дней | quarterly access |
| Glacier Flexible | $0.0036 | $0.01/GB + retrieval time | 90 дней | yearly access |
| Glacier Deep Archive | $0.00099 | $0.02/GB + 12h | 180 дней | regulatory archive |

### Lifecycle Terraform

```hcl
resource "aws_s3_bucket_lifecycle_configuration" "raw" {
  bucket = aws_s3_bucket.raw.id

  rule {
    id     = "tier-raw-by-age"
    status = "Enabled"

    transition {
      days          = 30
      storage_class = "STANDARD_IA"
    }
    transition {
      days          = 90
      storage_class = "GLACIER_IR"
    }
    transition {
      days          = 365
      storage_class = "DEEP_ARCHIVE"
    }
    expiration {
      days = 2555    # 7 лет (compliance)
    }
  }

  rule {
    id     = "abort-incomplete-multipart"
    status = "Enabled"
    abort_incomplete_multipart_upload {
      days_after_initiation = 3
    }
  }

  rule {
    id     = "expire-noncurrent-versions"
    status = "Enabled"
    noncurrent_version_expiration {
      noncurrent_days = 30
      newer_noncurrent_versions = 3
    }
  }
}
```

### Тихие killer'ы cost'а

1. **Incomplete multipart uploads** — failed `aws s3 cp` оставляет parts. Платится как Standard. Чисти через `abort_incomplete_multipart_upload`.
2. **Noncurrent versions** — каждое `MERGE INTO` Iceberg/Delta создаёт new file + старый становится noncurrent. Без expiration — unlimited rost. `noncurrent_version_expiration days=30`.
3. **Standard на logs/raw без access** — медиана log file читается раз. IA или Glacier IR.
4. **Cross-region replication** включено «на всякий» — 2x storage + transfer fees.
5. **Glue Crawler по cron каждый час** — Glue billed per DPU-минуту, easy $50/мес.

### Intelligent-Tiering

Лучший выбор для unknown / mixed access. Алгоритм:
- Frequent (default Standard) → если 30 дней не читали → Infrequent Access (-50%).
- Не читали 90 дней → Archive Instant Access (-75%).
- Не читали 180 дней (opt-in) → Archive Access (-95%).
- Не читали 730 дней (opt-in) → Deep Archive (-99%).

Monitoring fee $0.0025/1000 объектов. Для маленьких файлов (telemetry) считай — может не окупиться.

```hcl
transition {
  days          = 0   # сразу с создания
  storage_class = "INTELLIGENT_TIERING"
}
```

### Cost estimation

Простая формула для месяца:

```
storage_cost = sum_per_class(GB × $/GB/мес)
request_cost = (PUT × $0.005/1k) + (GET × $0.0004/1k)
retrieval_cost = (Glacier_GB × $/GB)  # только если retrieve
transfer_cost = egress_GB × $0.09/GB  # in-region свободно
```

Пример Retail 360 raw zone (1 TB/year, 30 дней Standard, 60 дней IA, 275 дней Glacier IR):
```
0.083 TB × 30/365 × $23 = $0.16  Standard part
0.166 TB × 60/365 × $12.5 = $0.34 IA
0.751 TB × 275/365 × $4 = $2.26  Glacier IR
≈ $2.80/мес vs $23 если бы всё лежало в Standard.
```

### Anti-patterns

- Lifecycle на slow-changing reference data (countries) — IA пенальти > Standard saving.
- Migration в Glacier для данных, по которым SQL queries из Athena — каждый retrieve платный.
- Versioning без expiration — explosion of noncurrent versions от Iceberg/Delta.
- One bucket для everything (logs + raw + silver) — нельзя per-prefix tier (можно через `filter { prefix = "..." }` в rule).

## Шаги

1. `terraform apply` lifecycle на raw bucket.
2. Проверь в Console → bucket → Management → Lifecycle.
3. Создай тестовый incomplete multipart upload и наблюдай его abort через 3 дня (или ускоренно через CLI list).
4. Прикинь monthly cost для своего volume.
5. Запиши `cost-estimate.md` для P12 review.

## Interactive scenario

> [!warning] Ситуация
> Bucket `retail360-raw` весит 800GB, биллинг показывает $18.40/мес — почти весь Standard. Архивные logs за 2 года там же в одном prefix `logs/`. Что делать?

> [!success]- Разбор
> 1. **Lifecycle с prefix filter** на `logs/` → IA через 7 дней, Glacier IR через 30, Deep Archive через 180.
> 2. **Сразу не мигрируй всё** — Glacier минимальный срок 90 дней, удалишь раньше → штраф.
> 3. После применения lifecycle — следующий `s3:ListObjectsV2` через 7 дней покажет смешанные classes. Storage cost упадёт со временем (миграция не мгновенная).
> 4. Проверь incomplete multipart uploads (`aws s3api list-multipart-uploads`).
> 5. Проверь noncurrent versions (`aws s3api list-object-versions --bucket ... --max-items 10`).

## AI prompts

> [!example] Lifecycle generator
> "Сгенерируй Terraform `aws_s3_bucket_lifecycle_configuration` для retail360 raw zone. Tiers: 30d → IA, 90d → Glacier IR, 365d → Deep Archive, 7y → expire. Также: abort incomplete multipart 3d, noncurrent version expire 30d."

> [!example] Cost calculator
> "У меня 5TB Parquet данных. 10% активно (читается раз в неделю), 30% medium (раз в месяц), 60% archive (раз в год). Прикинь месячный cost для трёх стратегий: всё Standard, custom lifecycle, Intelligent-Tiering."

## Quiz

См. [[quiz]] — 6 вопросов.

## Anki

См. [[anki|anki.csv]] — 6 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
infra/terraform/envs/dev/lifecycle.tf
docs/cost/cost-estimate.md
```

## Exit criteria

- [ ] Lifecycle rule applied на хотя бы один bucket через Terraform.
- [ ] `abort_incomplete_multipart_upload` rule добавлен в каждый bucket.
- [ ] Понимаешь min storage duration для Glacier (90 / 180 дней).
- [ ] Можешь прикинуть cost для своего volume.
- [ ] Понимаешь, почему Versioning без expiration опасен.

## Spaced repetition

- D1: 3 storage classes по цене ($/GB).
- D7: проверь Console → bucket sizing per storage class.
- D30: review всех buckets account'а на missing lifecycle.
