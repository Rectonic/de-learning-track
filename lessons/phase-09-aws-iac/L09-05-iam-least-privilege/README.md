---
lesson_code: L09-05
phase: 9
order: 5
title: IAM least privilege для pipeline
duration_hours: 2
prerequisites: [L09-03]
project: P12
artifacts: [iam.tf, policy-adr.md]
tags: [iam, security, terraform, aws, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> 90% AWS-инцидентов = слишком широкие IAM permissions. `*:*` policies — норма у джунов, ужас у security-команд. Этот урок — как написать IAM policy для pipeline (S3 read/write конкретный bucket, Glue read, Athena execute) и оформить ADR с обоснованием.

## Outcomes

После урока ты можешь:
1. Описать IAM роль и policy в Terraform.
2. Применить principle of least privilege к pipeline (Glue/Lambda/EC2).
3. Различить identity-based vs resource-based policies.
4. Использовать `aws_iam_policy_document` для читаемых policy.
5. Написать ADR-объяснение, почему такой scope правильный.

## Prerequisites

- [[L09-03-terraform-s3-basics|L09-03]].

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 9.
- `02_PROJECT_CATALOG.md` → P12 IAM hardening.

## Концепт

> [!abstract] Mental model
> IAM = «**Кто** может делать **что** на **каком ресурсе** при **каких условиях**?» 4 части: Principal (kто), Action (что), Resource (на чём), Condition (когда). Least privilege = только то, что нужно для текущей задачи. Каждое расширение — отдельный PR с обоснованием.

### Identity-based vs resource-based

- **Identity-based** policy — прикрепляется к user/role/group. Говорит: «этот principal может S3:GetObject на arn:bucket/*».
- **Resource-based** policy — на самом ресурсе (S3 bucket policy, KMS key policy). Говорит: «principal X может делать Y на этом bucket». Cross-account доступ требует **обе** стороны (identity + resource).

### Pipeline role в Terraform

```hcl
data "aws_iam_policy_document" "pipeline_assume" {
  statement {
    effect  = "Allow"
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["glue.amazonaws.com"]   # или ec2/lambda
    }
  }
}

resource "aws_iam_role" "pipeline" {
  name               = "retail360-pipeline"
  assume_role_policy = data.aws_iam_policy_document.pipeline_assume.json
}

data "aws_iam_policy_document" "pipeline_perms" {
  statement {
    sid    = "ReadRawWriteSilver"
    effect = "Allow"
    actions = [
      "s3:GetObject",
      "s3:ListBucket",
      "s3:PutObject",
      "s3:DeleteObject"
    ]
    resources = [
      aws_s3_bucket.raw.arn,
      "${aws_s3_bucket.raw.arn}/*",
      aws_s3_bucket.silver.arn,
      "${aws_s3_bucket.silver.arn}/*"
    ]
  }

  statement {
    sid       = "GlueCatalogRead"
    effect    = "Allow"
    actions   = ["glue:GetDatabase", "glue:GetTable", "glue:GetPartitions"]
    resources = ["*"]   # Glue API не поддерживает per-resource на чтение
  }

  statement {
    sid       = "CloudWatchLogs"
    effect    = "Allow"
    actions   = ["logs:CreateLogStream", "logs:PutLogEvents"]
    resources = ["arn:aws:logs:*:*:log-group:/aws/glue/*"]
  }
}

resource "aws_iam_policy" "pipeline" {
  name   = "retail360-pipeline-policy"
  policy = data.aws_iam_policy_document.pipeline_perms.json
}

resource "aws_iam_role_policy_attachment" "pipeline" {
  role       = aws_iam_role.pipeline.name
  policy_arn = aws_iam_policy.pipeline.arn
}
```

### Anti-patterns

| Anti-pattern | Проблема | Правильно |
|---|---|---|
| `Action: "*"` | Может всё | Список конкретных API |
| `Resource: "*"` (на S3) | Все buckets account'а | `arn:aws:s3:::retail360-*` |
| `AdministratorAccess` на pipeline | Любая ошибка кода = инцидент | Custom policy с минимумом |
| Один role на всех | Sharing = no isolation | Per-pipeline / per-team role |
| Hardcoded keys в коде | Утечка | IAM role + STS / IRSA / Instance Profile |

### Conditions

```hcl
condition {
  test     = "StringEquals"
  variable = "aws:SourceVpce"
  values   = ["vpce-1234"]
}
```

Запретить доступ из публичного интернета — только через VPC endpoint.

```hcl
condition {
  test     = "Bool"
  variable = "aws:MultiFactorAuthPresent"
  values   = ["true"]
}
```

Force MFA для destructive actions (delete bucket).

### Access Analyzer

AWS Access Analyzer (бесплатно): сканирует policy на резу public/cross-account доступа. Включи на account-level (`aws_accessanalyzer_analyzer` resource).

### Policy testing

- `aws iam simulate-principal-policy` — тестируй allow/deny не вживую.
- IAM Policy Simulator в Console.
- `aws_iam_policy_document` validate в `terraform validate`.

## Шаги

1. Создай pipeline role + policy в Terraform.
2. Прикрепи к Glue Job/EC2 instance profile.
3. `aws iam simulate-principal-policy` для допустимого action — проверь allow.
4. То же для запрещённого — проверь deny.
5. Напиши ADR-0011 с обоснованием scope.

## Interactive scenario

> [!warning] Ситуация
> Pipeline пишет в `s3://retail360-silver/orders/`. Аналитик случайно запушил pipeline-код, который пытается читать `s3://hr-secrets/`. Code review пропустил.

> [!success]- Разбор
> Если IAM policy = `s3:GetObject` на `arn:aws:s3:::*` → код успешно прочитает HR-secrets. **Утечка.** Правильно: resource scoped только на `arn:aws:s3:::retail360-*`. Тогда любая попытка читать другой bucket → 403 → ошибка → fix в коде.
>
> Это и есть «defense in depth»: даже если бага в коде дойдёт до prod, IAM не даст ему сделать вред.

## AI prompts

> [!example] Policy review prompt
> "Ревью моего IAM policy. Цель: pipeline пишет в S3 silver bucket, читает Glue Catalog, пишет логи в CloudWatch. Назови, какие statements избыточны и какие условия (conditions) добавить."

> [!example] ADR template
> "Сформируй ADR-0011 «IAM scope для retail360-pipeline» по шаблону: Status, Context, Decision, Consequences, Alternatives. Включи список разрешённых API и обоснование каждого."

## Quiz

См. [[quiz]] — 6 вопросов.

## Anki

См. [[anki|anki.csv]] — 6 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
infra/terraform/envs/dev/iam.tf
adr/0011-pipeline-iam-scope.md
```

## Exit criteria

- [ ] IAM role + policy созданы через Terraform.
- [ ] `simulate-principal-policy` подтверждает allow на нужное и deny на лишнее.
- [ ] ADR-0011 описывает scope с обоснованием.
- [ ] Понимаешь, чем identity-based отличается от resource-based.
- [ ] Можешь объяснить anti-pattern `Resource: "*"`.

## Spaced repetition

- D1: 4 части IAM (Principal/Action/Resource/Condition).
- D7: добавить второй pipeline role с другим scope.
- D30: review всех ролей account'а на over-scoping.
