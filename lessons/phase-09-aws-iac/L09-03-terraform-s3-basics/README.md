---
lesson_code: L09-03
phase: 9
order: 3
title: Terraform basics — S3 bucket
duration_hours: 2
prerequisites: [L09-01, L09-02]
project: P12
artifacts: [main.tf, terraform.tfstate, README]
tags: [terraform, iac, s3, aws, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Terraform — стандарт IaC для AWS. Manual click-ops в Console = drift, no review, no rollback. Terraform = code review, plan/apply discipline, audit trail в state. Этот урок — first usable resource (S3 bucket) с правильным state-management. Дальше Phase 09 уроки добавляют Glue, Athena, IAM, Secrets, lifecycle на той же базе.

## Outcomes

После урока ты можешь:
1. Установить Terraform и инициализировать рабочую директорию.
2. Написать `main.tf` с провайдером AWS и `aws_s3_bucket`.
3. Объяснить разницу `init` / `plan` / `apply` / `destroy`.
4. Настроить **remote state** в S3 + DynamoDB lock.
5. Понимать, что такое drift и как его избежать.

## Prerequisites

- [[L09-01-aws-free-tier-setup|L09-01]] — AWS profile.
- [[L09-02-localstack-aws-mocks|L09-02]] — LocalStack для бесплатного dev.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 9.
- `02_PROJECT_CATALOG.md` → P12 IaC.

## Концепт

> [!abstract] Mental model
> Terraform = «**desired state**» текстом → diff с current state → провайдер делает API calls. State (tfstate) — JSON-файл с тем, что Terraform создал. Remote state в S3 — чтобы команда видела одинаковую истину; DynamoDB lock — чтобы два apply'а не убили друг друга. ВСЕГДА ревьюешь `plan` до `apply`. Никогда не правь tfstate руками.

### Минимальный `main.tf`

```hcl
terraform {
  required_version = ">= 1.6"
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 5.40" }
  }
}

provider "aws" {
  profile = "retail360-dev"
  region  = "us-east-1"
}

resource "aws_s3_bucket" "raw" {
  bucket = "retail360-raw-${random_id.suffix.hex}"
  tags = { Project = "retail360", Layer = "raw" }
}

resource "random_id" "suffix" { byte_length = 4 }

resource "aws_s3_bucket_versioning" "raw" {
  bucket = aws_s3_bucket.raw.id
  versioning_configuration { status = "Enabled" }
}

resource "aws_s3_bucket_public_access_block" "raw" {
  bucket                  = aws_s3_bucket.raw.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_server_side_encryption_configuration" "raw" {
  bucket = aws_s3_bucket.raw.id
  rule {
    apply_server_side_encryption_by_default { sse_algorithm = "AES256" }
  }
}

output "raw_bucket" { value = aws_s3_bucket.raw.id }
```

### Lifecycle команд

```bash
terraform init        # скачивает providers, инициализирует backend
terraform fmt -check  # формат code style
terraform validate    # синтаксис + ссылки
terraform plan        # показывает diff (читай его!)
terraform apply       # применяет с подтверждением
terraform destroy     # удаляет всё (для dev)
```

`terraform plan -out=tfplan` + `terraform apply tfplan` — атомарно: ты ревьюишь именно то, что применяешь.

### Remote state

Без remote state — `terraform.tfstate` лежит локально, команда не видит изменений других. Стандарт:
- **S3 backend** — хранение tfstate.
- **DynamoDB table** — distributed lock (один apply за раз).

```hcl
terraform {
  backend "s3" {
    bucket         = "retail360-tfstate"
    key            = "envs/dev/main.tfstate"
    region         = "us-east-1"
    dynamodb_table = "retail360-tflock"
    encrypt        = true
  }
}
```

> [!warning] Bootstrap problem
> Bucket для tfstate нельзя создать тем же Terraform, который его использует. Создай **bootstrap stack** руками или CLI: 1) `aws s3 mb`, 2) `aws dynamodb create-table` с PK `LockID` (String), 3) versioning enable. Затем добавь backend block и `terraform init -migrate-state`.

### Drift и discipline

- **Drift** = кто-то изменил resource через Console → tfstate отстаёт → `terraform plan` хочет «откатить».
- Дисциплина: **никогда** не меняй prod resources через Console. Только PR + plan + apply.
- `terraform plan` в CI на каждый PR (см. L05-09 паттерн для dbt).

### LocalStack путь (бесплатный)

Override провайдер:
```hcl
provider "aws" {
  access_key                  = "test"
  secret_key                  = "test"
  region                      = "us-east-1"
  skip_credentials_validation = true
  skip_requesting_account_id  = true
  s3_use_path_style           = true
  endpoints {
    s3       = "http://localhost:4566"
    dynamodb = "http://localhost:4566"
  }
}
```

Или используй `tflocal` wrapper из L09-02 (`brew install terraform-local`).

## Шаги

1. `brew install terraform`.
2. `terraform init` в `sandbox/`.
3. `terraform plan` — прочитай diff построчно.
4. `terraform apply` → подтверди → проверь bucket в Console.
5. (Опционально) bootstrap remote state.
6. `terraform destroy` для cleanup.

## Interactive scenario

> [!warning] Ситуация
> `terraform apply` падает: `BucketAlreadyExists`. Bucket name «retail360-raw» — global namespace.

> [!success]- Разбор
> S3 bucket names — globally unique across ALL AWS accounts. Решение:
> 1. Использовать `random_id` или `random_pet` для уникального суффикса.
> 2. Включить project + env + account_id в имя: `retail360-raw-${data.aws_caller_identity.current.account_id}`.
> 3. На LocalStack этой проблемы нет — namespace локальный.

## AI prompts

> [!example] Code review prompt
> "Ревью моего main.tf: фокус на security (encryption, public access block), naming, тэгах. Назови 3 проблемы и предложи fix. Не пиши code — только рекомендации."

> [!example] State migration prompt
> "У меня сейчас local backend. Нужно переехать на S3 backend. Распиши шаги bootstrap (создание bucket + DynamoDB), terraform init -migrate-state, проверка."

## Quiz

См. [[quiz]] — 6 вопросов.

## Anki

См. [[anki|anki.csv]] — 6 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
infra/terraform/envs/dev/main.tf
infra/terraform/envs/dev/backend.tf
infra/terraform/.gitignore         # .terraform/, *.tfvars (с secrets)
```

## Exit criteria

- [ ] `terraform apply` создаёт S3 bucket с versioning + encryption + PAB.
- [ ] `terraform plan` после apply показывает «No changes».
- [ ] Понимаешь, что такое state и зачем remote backend.
- [ ] Понимаешь, что такое drift.
- [ ] Можешь повторить bootstrap remote state шагами.

## Spaced repetition

- D1: повторить 3 lifecycle команды (init/plan/apply).
- D7: написать second resource (DynamoDB table) и применить.
- D30: построить module из этих resources.
