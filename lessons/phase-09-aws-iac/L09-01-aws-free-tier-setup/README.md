---
lesson_code: L09-01
phase: 9
order: 1
title: AWS Free Tier setup, CLI, профили
duration_hours: 1.5
prerequisites: [L00-06]
project: P12
artifacts: [aws-config, budget-alarm.json]
tags: [aws, cli, free-tier, budgets, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> AWS — основной cloud для DE в России и СНГ + США. Free Tier позволяет учиться без счетов >$5/мес — но **только если** ты правильно настроишь профили, региональные дефолты и **budget alarm**, который пишет письмо при первых $1. Этот урок ставит фундамент для всех следующих Phase 09 уроков.

## Outcomes

После урока ты можешь:
1. Создать AWS account, IAM admin user (НЕ root для daily work).
2. Настроить `~/.aws/config` и `~/.aws/credentials` с named profile (`retail360-dev`).
3. Установить AWS CLI v2 и проверить `aws sts get-caller-identity`.
4. Создать `AWS Budgets` alarm на $5/мес с email notification.
5. Знать, что попадает в Free Tier для DE-задач (S3 5GB, Lambda 1M req, Athena по-нагрузке).

## Prerequisites

- [[L00-06-secrets-and-config-hygiene|L00-06]] — `.env`, secrets discipline.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 9 (AWS).
- `05_RESOURCE_MAP.md` → AWS Free Tier ссылки.
- `06_WEEKLY_OPERATING_SYSTEM.md` → on-call cost discipline.

## Концепт

> [!abstract] Mental model
> AWS — pay-as-you-go. Free Tier = 12 месяцев частично-бесплатных квот + always-free для некоторых сервисов. Тебе **обязательно** нужны: 1) IAM user (не root), 2) MFA на root, 3) **AWS Budgets** alarm на $5 и $20, 4) named profile в CLI чтобы не путать accounts. Cost разбегается из-за: NAT Gateway ($32/мес), Glue crawlers, оставленных EMR кластеров, S3 Standard для огромных датасетов.

### Что есть в Free Tier для DE

| Сервис | Free quota | Урок |
|---|---|---|
| S3 | 5 GB Standard, 20k GET, 2k PUT | L09-03, L09-07 |
| Lambda | 1M requests, 400k GB-sec | L09-08 |
| Glue | 1M Data Catalog requests free always | L09-04 |
| Athena | По объёму scan'а ($5/TB после порога) | L09-04 |
| CloudWatch | 10 metrics, 5GB ingest | везде |
| Secrets Manager | Платный с 1-го секрета (~$0.40/мес/секрет) | L09-06 |

### Шаги setup

#### 1. Создай AWS account

1. https://aws.amazon.com/ → Create account.
2. **Сразу включи MFA на root** (Authy/1Password/Yubikey). Root login потом только в крайних случаях.
3. Settings → Billing preferences → enable «Receive Free Tier usage alerts».

#### 2. IAM admin user

В IAM Console:
```
Users → Create user → "boris-admin"
  ✓ Provide user access to console
  Set permissions:
    ✓ Attach policies directly
    ✓ AdministratorAccess  (только для обучения; в проде — least privilege, см. L09-05)
```

После создания → Security credentials → Create access key → CLI use case → скачай CSV. **Это твой `aws_access_key_id` + `aws_secret_access_key`.**

#### 3. Установка AWS CLI v2

```bash
# macOS
brew install awscli
aws --version  # aws-cli/2.15.x

# или official installer
curl "https://awscli.amazonaws.com/AWSCLIV2.pkg" -o "AWSCLIV2.pkg"
sudo installer -pkg AWSCLIV2.pkg -target /
```

#### 4. Configure named profile

```bash
aws configure --profile retail360-dev
# AWS Access Key ID: <из CSV>
# AWS Secret Access Key: <из CSV>
# Default region name: us-east-1   # дешевле всех сервисов в начале
# Default output format: json
```

Файлы:
- `~/.aws/credentials` — keys per profile.
- `~/.aws/config` — region, output, role assumption.

> [!tip] Проверка
> ```bash
> aws sts get-caller-identity --profile retail360-dev
> # {
> #   "UserId": "AIDA...",
> #   "Account": "123456789012",
> #   "Arn": "arn:aws:iam::123456789012:user/boris-admin"
> # }
> ```

#### 5. Budget alarm

В консоли: Billing → Budgets → Create budget → Cost budget.

Или CLI (см. `sandbox/templates/budget-alarm.json`):

```bash
aws budgets create-budget \
    --account-id $(aws sts get-caller-identity --query Account --output text --profile retail360-dev) \
    --budget file://sandbox/templates/budget-alarm.json \
    --notifications-with-subscribers file://sandbox/templates/budget-notifications.json \
    --profile retail360-dev
```

Двухуровневые алерты: $1 (warning), $5 (action — выключи всё).

#### 6. Cost Explorer

Включи Cost Explorer (Billing → Cost Explorer) — задержка 24h, но позволяет видеть spend per service. Без него у тебя слепое пятно.

### Anti-patterns

- **Root user для daily work** → потеря root = потеря всего. Только IAM users + MFA.
- **Один account на всё** → если что-то протекло — сложно изолировать. Multi-account через AWS Organizations — позже.
- **Default profile == prod** → опечатка `aws s3 rb s3://prod-bucket` без profile → катастрофа. Всегда `--profile`.
- **Без budget alarm** → NAT Gateway за ночь $30+. Не в шутку.

## Шаги

1. Создай AWS account + MFA на root.
2. IAM admin user + access key.
3. `aws configure --profile retail360-dev`.
4. `aws sts get-caller-identity --profile retail360-dev`.
5. Создай budget на $5 с email notification.
6. Включи Cost Explorer.

## Interactive scenario

> [!warning] Ситуация
> Друг показал свой AWS bill — $87 за неделю. У него учебный Glue crawler работал 24/7, NAT Gateway оставлен после Terraform plan, и S3 Standard на 100GB Parquet логов.

> [!success]- Разбор
> Все три — типичные «утечки». Защита:
> 1. **Glue crawler** — schedule только on-demand или раз в день (не каждый час). Free tier — 1M Catalog requests, но crawler != catalog request.
> 2. **NAT Gateway** ($0.045/час + $0.045/GB) — самый коварный. Учебно: используй public subnet или VPC endpoint вместо NAT.
> 3. **S3 Standard на логи** — переключи на Intelligent-Tiering или S3 Glacier IR. Lifecycle rule (см. L09-07).
>
> Profilactica: **Budget alarm на $5** + еженедельный взгляд в Cost Explorer.

## AI prompts

> [!example] Free Tier checker
> "Я создал AWS account и собираюсь учиться DE. Перечисли минимальный setup для безопасной работы в Free Tier: IAM, MFA, profiles, budget. По каждому шагу — команда CLI или клик в консоли + почему это нужно."

> [!example] Cost forecast
> "У меня план: S3 (10 GB), Glue catalog (DDL only), Athena (10 GB scan/мес), Lambda (100k req), CloudWatch (logs из Lambda). Прикинь monthly cost после Free Tier 12 мес. Где ловушки?"

## Quiz

См. [[quiz]] — 6 вопросов.

## Anki

См. [[anki|anki.csv]] — 6 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
infra/aws-bootstrap/README.md
infra/aws-bootstrap/budget-alarm.json
~/.aws/config           # named profile retail360-dev
```

## Exit criteria

- [ ] `aws sts get-caller-identity --profile retail360-dev` возвращает твой Account ID.
- [ ] MFA на root, IAM admin user используется для daily.
- [ ] Budget alarm $5 active, email подтверждён.
- [ ] Cost Explorer включён.
- [ ] Понимаешь, какие сервисы Free Tier и какие — нет.

## Spaced repetition

- D1: повторить 5 шагов setup.
- D7: проверить bill через `aws ce get-cost-and-usage`.
- D30: review Free Tier usage и quota proximity.
