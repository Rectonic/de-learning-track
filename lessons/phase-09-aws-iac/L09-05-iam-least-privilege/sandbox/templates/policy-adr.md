# ADR-0011: Scope IAM роли retail360-pipeline

## Status
Accepted — 2026-04-28.

## Context
Pipeline (Glue Job) читает raw S3 zone, пишет silver, читает Glue Catalog для metadata, пишет логи в CloudWatch. Любая ошибка в pipeline-коде, имеющая широкие permissions, потенциально превращается в инцидент.

## Decision
Создать отдельную IAM role `retail360-pipeline` со следующим scope:

| Statement | API | Resource | Обоснование |
|---|---|---|---|
| ReadRaw | `s3:GetObject`, `s3:ListBucket` | `arn:.../retail360-raw-*` | pipeline читает только свою raw зону |
| WriteSilver | `s3:PutObject`, `s3:DeleteObject`, `s3:ListBucket`, `s3:GetObject` | `arn:.../retail360-silver-*` | пишет в свою silver, может читать back для validation |
| ForceEncryption (Deny) | `s3:PutObject` | silver bucket | Deny если `x-amz-server-side-encryption != AES256` — гарантирует encryption at rest |
| GlueCatalogRead | `glue:Get*` (только read) | `*` | Glue read API не поддерживает per-DB scope; ограничено read-only |
| CloudWatchLogs | `logs:Put/Create*` | `arn:...:log-group:/aws/glue/*` | scope на свой log group prefix |

Trust policy: `Principal: Service: glue.amazonaws.com`.

## Consequences
**Positive**
- Pipeline ошибки не могут утащить данные из других buckets.
- Force encryption — defense-in-depth.
- Все permissions версионируются в Git (ревью + history).

**Negative**
- При добавлении нового bucket нужен PR в IAM. Slow по сравнению с `s3:*`.
- Glue Catalog scope — `*`, не идеально, но ограничено GET-операциями.

## Alternatives rejected
- **AdministratorAccess** — широкий blast radius, отвергнуто.
- **Resource-based bucket policy вместо identity** — труднее аудитить, IAM role даёт consistent контроль.
- **Per-team role** — отложено до multi-account migration.

## Verification
- `aws iam simulate-principal-policy` подтверждает allow на нужные действия и deny на запрещённые.
- `tfsec`/`checkov` в CI — нет findings высокой severity.

## Review
Через 6 мес. (`2026-10-28`) — пересмотреть на основании CloudTrail (Netflix repokid pattern).
