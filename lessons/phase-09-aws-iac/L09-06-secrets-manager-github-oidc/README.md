---
lesson_code: L09-06
phase: 9
order: 6
title: AWS Secrets Manager + GitHub OIDC
duration_hours: 2
prerequisites: [L09-05, L03-04]
project: P12
artifacts: [oidc.tf, secrets.tf, deploy.yml]
tags: [secrets, oidc, github-actions, terraform, aws, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Hardcoded `AWS_ACCESS_KEY_ID` в GitHub Secrets — анти-паттерн (long-lived ключи, ротация боль). Современный путь: **GitHub OIDC** → AWS STS даёт **short-lived** credentials per workflow run, без сохранения секретов. И **Secrets Manager** хранит DB passwords / API keys, pipeline их read-only достаёт из IAM role.

## Outcomes

После урока ты можешь:
1. Настроить GitHub OIDC provider в AWS (`aws_iam_openid_connect_provider`).
2. Создать deploy role с trust policy на конкретный репо/branch.
3. Использовать `aws-actions/configure-aws-credentials@v4` без long-lived ключей.
4. Создать секрет в Secrets Manager и достать его в pipeline.
5. Знать cost ($0.40/секрет/мес) и когда хватит SSM Parameter Store SecureString.

## Prerequisites

- [[L09-05-iam-least-privilege|L09-05]] — IAM roles + trust policy.
- [[L03-04-github-actions-lint-test|L03-04]] — GitHub Actions workflows.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 9.
- `02_PROJECT_CATALOG.md` → P12.

## Концепт

> [!abstract] Mental model
> **OIDC** = OpenID Connect, открытый стандарт identity tokens. GitHub Actions для каждого workflow выдаёт JWT (issuer = `https://token.actions.githubusercontent.com`). AWS STS принимает JWT (если verified против OIDC provider) и возвращает temporary AWS credentials. Никакие AWS keys не лежат в GitHub. Trust policy ограничивает: только этот repo + этот branch + этот environment.

### Setup OIDC provider

```hcl
data "tls_certificate" "github" {
  url = "https://token.actions.githubusercontent.com/.well-known/openid-configuration"
}

resource "aws_iam_openid_connect_provider" "github" {
  url             = "https://token.actions.githubusercontent.com"
  client_id_list  = ["sts.amazonaws.com"]
  thumbprint_list = [data.tls_certificate.github.certificates[0].sha1_fingerprint]
}
```

### Deploy role с repo scope

```hcl
data "aws_iam_policy_document" "github_assume" {
  statement {
    effect  = "Allow"
    actions = ["sts:AssumeRoleWithWebIdentity"]

    principals {
      type        = "Federated"
      identifiers = [aws_iam_openid_connect_provider.github.arn]
    }

    condition {
      test     = "StringEquals"
      variable = "token.actions.githubusercontent.com:aud"
      values   = ["sts.amazonaws.com"]
    }

    condition {
      test     = "StringLike"
      variable = "token.actions.githubusercontent.com:sub"
      values   = ["repo:boriskattakhodjaev/retail-360-data-platform:ref:refs/heads/main"]
    }
  }
}

resource "aws_iam_role" "github_deploy" {
  name               = "retail360-github-deploy"
  assume_role_policy = data.aws_iam_policy_document.github_assume.json
}

# Прикрепи минимально нужные permissions (terraform apply scope)
resource "aws_iam_role_policy_attachment" "deploy_perms" {
  role       = aws_iam_role.github_deploy.name
  policy_arn = aws_iam_policy.deploy_minimum.arn
}
```

`sub` claim — самое важное условие. Варианты:
- `repo:OWNER/REPO:ref:refs/heads/main` — только main branch.
- `repo:OWNER/REPO:environment:production` — только GitHub Environment `production`.
- `repo:OWNER/REPO:pull_request` — для PR (опасно, обычно read-only).

> [!warning] Anti-pattern
> `repo:OWNER/REPO:*` — любая ветка, любой PR fork может assume. Никогда так не делай.

### GitHub workflow

```yaml
# .github/workflows/deploy.yml
permissions:
  id-token: write   # ← обязательно для OIDC JWT
  contents: read

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - uses: aws-actions/configure-aws-credentials@v4
        with:
          role-to-assume: arn:aws:iam::123456789012:role/retail360-github-deploy
          aws-region: us-east-1

      - run: aws sts get-caller-identity   # доказательство что credentials работают
      - run: terraform apply -auto-approve
```

### Secrets Manager

```hcl
resource "aws_secretsmanager_secret" "db_password" {
  name        = "retail360/dev/postgres/password"
  description = "Postgres password for retail360 dev"
}

resource "aws_secretsmanager_secret_version" "db_password" {
  secret_id     = aws_secretsmanager_secret.db_password.id
  secret_string = jsonencode({ username = "retail", password = "REPLACE_AT_RUNTIME" })

  lifecycle {
    ignore_changes = [secret_string]   # реальное значение ставится вне Terraform
  }
}
```

В pipeline:
```python
import boto3, json
sm = boto3.client("secretsmanager")
resp = sm.get_secret_value(SecretId="retail360/dev/postgres/password")
creds = json.loads(resp["SecretString"])
```

### Secrets Manager vs SSM Parameter Store

| Свойство | Secrets Manager | SSM Parameter Store |
|---|---|---|
| Cost | $0.40/секрет/мес + $0.05/10k API calls | Free до 10k Standard params |
| Auto-rotation | да (RDS native, Lambda для остального) | нет |
| Cross-account | resource policy | через KMS share |
| Размер | 64KB | 4KB Standard, 8KB Advanced |
| KMS | автоматический | по выбору |

**Правило:** auto-rotated secrets (DB, Redshift) → Secrets Manager. Конфиг + некритичные API keys → SSM SecureString.

### Anti-patterns

- `aws_access_key_id` в GitHub Secrets — long-lived, нет audit trail, не ротируется.
- Hardcoded password в `.env` в repo.
- Secret в Terraform state (`tfstate` без encryption).
- Один секрет на dev+prod.
- Неограниченный `secretsmanager:*` — сompromise role = compromise всех секретов.

## Шаги

1. Один раз — Terraform apply OIDC provider + deploy role.
2. Добавь `permissions: id-token: write` в workflow.
3. Используй `configure-aws-credentials@v4` с `role-to-assume`.
4. Workflow запускается → проверь что `aws sts get-caller-identity` показывает assumed role.
5. (Опционально) создай secret и достань в pipeline.

## Interactive scenario

> [!warning] Ситуация
> Старый workflow использует `AWS_ACCESS_KEY_ID` из GitHub Secrets. Ключ принадлежит admin user. CI ломается каждые 90 дней (rotation).

> [!success]- Разбор
> Миграция на OIDC:
> 1. `terraform apply` OIDC provider + deploy role с минимальными permissions (не Admin).
> 2. Замени step `aws-actions/configure-aws-credentials` — role-to-assume вместо access-key-id.
> 3. Удалить `permissions: id-token: write` отсутствует → JWT не выдаётся → добавить.
> 4. Test workflow → видишь `assumed-role/retail360-github-deploy/...`.
> 5. **После успешного перехода — деактивировать access key admin user'а.**
>
> Profit: zero rotation, zero shared secrets, audit trail в CloudTrail per workflow run.

## AI prompts

> [!example] Trust policy generator
> "Сгенерируй IAM trust policy для GitHub OIDC. Repo: boris/retail360. Allow только main branch и environment 'production'. Обоснуй каждое условие в комментариях."

> [!example] Secrets vs SSM choice
> "У меня список параметров: Postgres password (rotate ежемесячно), API key Stripe, S3 bucket name, Slack webhook. Распиши, что в Secrets Manager, что в SSM SecureString, что в plain SSM, что в repo. Обоснуй cost."

## Quiz

См. [[quiz]] — 6 вопросов.

## Anki

См. [[anki|anki.csv]] — 6 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
infra/terraform/envs/dev/oidc.tf
infra/terraform/envs/dev/secrets.tf
.github/workflows/deploy.yml         # OIDC-style
```

## Exit criteria

- [ ] OIDC provider + deploy role созданы Terraform'ом.
- [ ] Workflow с `permissions: id-token: write` успешно вызывает `aws sts get-caller-identity`.
- [ ] Trust policy ограничивает только нужный repo + branch.
- [ ] (Bonus) secret создан, pipeline его читает.
- [ ] Понимаешь, когда Secrets Manager, когда SSM.

## Spaced repetition

- D1: 3 параметра в trust policy `sub` claim (repo, branch, environment).
- D7: добавить второй workflow для PR с read-only role.
- D30: review всех access keys account'а — что осталось long-lived.
