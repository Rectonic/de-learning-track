---
quiz_for: L09-07
---

# Quiz — L09-07

> [!question] 1. Storage classes по убыванию storage cost.
> Confidence: ___/5
>
> > [!success]- Ответ
> > Standard ($0.023) > Standard-IA ($0.0125) > OneZone-IA ($0.01) > Glacier IR ($0.004) > Glacier Flexible ($0.0036) > Glacier Deep Archive ($0.00099). Intelligent-Tiering ≈ Standard + monitoring fee.

> [!question] 2. Что такое incomplete multipart uploads и почему они опасны?
> Confidence: ___/5
>
> > [!success]- Ответ
> > При больших uploads S3 разбивает на parts. Если upload обрывается (network/CI failure) — parts остаются в bucket'е invisible через `aws s3 ls`. Платятся как Standard. Решение: `abort_incomplete_multipart_upload` rule (3-7 дней).

> [!question] 3. Почему versioning без expiration noncurrent — bomb для Iceberg/Delta?
> Confidence: ___/5
>
> > [!success]- Ответ
> > Каждое `MERGE INTO` или `OPTIMIZE` создаёт новые data files + старые становятся noncurrent versions. Без `noncurrent_version_expiration` — unlimited рост storage. Через год: $50 ожидал, $500 пришло. Решение: `noncurrent_days = 30, newer_noncurrent_versions = 3`.

> [!question] 4. Минимальный срок хранения в Glacier классах.
> Confidence: ___/5
>
> > [!success]- Ответ
> > Glacier Instant Retrieval — 90 дней. Glacier Flexible — 90 дней. Deep Archive — 180 дней. Удаление раньше → пеня (платишь за весь minimum). Поэтому НЕ делай transition в Glacier для часто меняющихся данных (Iceberg snapshots).

> [!question] 5. Когда Intelligent-Tiering лучше custom lifecycle?
> Confidence: ___/5
>
> > [!success]- Ответ
> > Когда access pattern неизвестен или mixed. IT автоматически перемещает между tiers. Минусы: monitoring fee $0.0025/1000 объектов — может перевесить saving для миллионов мелких файлов. Хорошо для blobs > 128KB. Для понятного «logs устаревают через 30 дней» — лучше custom rule.

> [!question] 6. Какие 5 источников unexpected S3 cost?
> Confidence: ___/5
>
> > [!success]- Ответ
> > 1. Incomplete multipart uploads.
> > 2. Noncurrent versions без expiration.
> > 3. Standard на cold logs/raw без lifecycle.
> > 4. Cross-region replication «на всякий».
> > 5. Glue crawler по cron + Athena $5/TB scan без partitions.
