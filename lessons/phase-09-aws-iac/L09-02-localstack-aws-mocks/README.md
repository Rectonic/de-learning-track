---
lesson_code: L09-02
phase: 9
order: 2
title: LocalStack для AWS-моков
duration_hours: 1.5
prerequisites: [L03-02, L09-01]
project: P12
artifacts: [localstack-compose.yml, smoke-test.sh]
tags: [aws, localstack, dev-loop, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Каждый раз поднимать реальные AWS ресурсы для разработки = время + деньги + risk забыть удалить. **LocalStack** = Docker-контейнер с mock-реализацией S3/Glue/Athena/Lambda/SQS/SNS/IAM. Локально, бесплатно, быстро. Не заменяет prod, но 80% dev loop'а проходит на LocalStack.

## Outcomes

После урока ты можешь:
1. Поднять LocalStack через docker-compose с нужными сервисами.
2. Настроить второй AWS profile `localstack` с endpoint override.
3. Создать S3 bucket, положить файл, прочитать через LocalStack.
4. Знать ограничения: что Community LocalStack умеет vs Pro.

## Prerequisites

- [[L03-02-docker-compose-app-postgres-minio|L03-02]] — docker compose навыки.
- [[L09-01-aws-free-tier-setup|L09-01]] — AWS CLI installed.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 9.
- `06_WEEKLY_OPERATING_SYSTEM.md` → dev loop discipline.

## Концепт

> [!abstract] Mental model
> LocalStack — фейковая AWS API на `http://localhost:4566`. Все S3/SQS/Glue вызовы идут туда вместо `s3.us-east-1.amazonaws.com`. AWS SDK не знает разницы — мы только подменяем `endpoint_url`. Free Community edition покрывает: S3, SQS, SNS, Lambda, IAM, DynamoDB, Glue (basic), Athena (basic), Step Functions. Pro edition: ECS, EMR, MSK, RDS Postgres, advanced Glue.

### Архитектура dev loop

```
┌──────────────┐                      ┌────────────────┐
│ python boto3 │ ── endpoint_url ───► │  LocalStack    │
│  / awscli    │   localhost:4566     │  Docker        │
└──────────────┘                      │  (S3,SQS,Glue) │
                                      └────────────────┘
```

В Terraform — параметр `endpoints` блок указывает на LocalStack.

### docker-compose

См. `sandbox/templates/docker-compose.yml`. Минимум:

```yaml
services:
  localstack:
    image: localstack/localstack:3.4
    ports:
      - "4566:4566"
    environment:
      - SERVICES=s3,glue,athena,sqs,iam,sts
      - PERSISTENCE=1
      - DEBUG=0
    volumes:
      - localstack-data:/var/lib/localstack
      - /var/run/docker.sock:/var/run/docker.sock
volumes:
  localstack-data:
```

### AWS profile с endpoint

`~/.aws/config`:
```ini
[profile localstack]
region = us-east-1
output = json
endpoint_url = http://localhost:4566
```

`~/.aws/credentials`:
```ini
[localstack]
aws_access_key_id = test
aws_secret_access_key = test
```

(LocalStack принимает любые credentials.)

### Smoke test

```bash
# create bucket
aws s3 mb s3://retail360-dev --profile localstack

# upload
echo "hello" > /tmp/x.txt
aws s3 cp /tmp/x.txt s3://retail360-dev/ --profile localstack

# list
aws s3 ls s3://retail360-dev/ --profile localstack

# download
aws s3 cp s3://retail360-dev/x.txt /tmp/y.txt --profile localstack
```

В Python:
```python
import boto3
s3 = boto3.client("s3", endpoint_url="http://localhost:4566",
                       aws_access_key_id="test", aws_secret_access_key="test",
                       region_name="us-east-1")
s3.list_buckets()
```

### Ограничения Community

| Сервис | Уровень | Notes |
|---|---|---|
| S3 | full | работает «как настоящий» |
| SQS, SNS, IAM, STS, Lambda | high | повседневная работа OK |
| Glue Catalog | partial | DDL OK, crawlers нет |
| Athena | partial | SELECT по S3 file работает, не все DDL |
| Step Functions | partial | basics |
| EMR, MSK, RDS | Pro only | используй реальные или их аналоги (Kafka из L08-01) |

> [!tip] Когда LocalStack не подходит
> - Платный workshop требует реального S3 lifecycle (Pro feature).
> - IAM policy testing — fidelity ограничена. Реальный IAM ловит больше edge cases.
> - Performance benchmarks — LocalStack не показатель prod latency.

### Альтернативы

- **MinIO** — только S3, но более production-like (используется в Phase 04).
- **Moto** — Python in-process mock для unit-тестов (`@mock_aws` decorator). Лучше для тестов, не для dev loop.
- **AWS Free Tier** — реальный AWS, медленнее, опаснее, но fidelity 100%.

## Шаги

1. Подними `docker compose up -d`.
2. Health check: `curl http://localhost:4566/_localstack/health`.
3. Настрой profile `localstack`.
4. `aws s3 mb s3://test --profile localstack`.
5. Smoke test через `sandbox/templates/smoke-test.sh`.

## Interactive scenario

> [!warning] Ситуация
> Коллега жалуется: «У меня Terraform plan на LocalStack показывает success, а на real AWS — IAM permission denied на тех же ресурсах». Что не так?

> [!success]- Разбор
> LocalStack по умолчанию **разрешает всё** — IAM есть, но не enforced. `terraform apply` создаст ресурсы под LocalStack root user без проверки policy. На real AWS IAM строго проверяет. Решение: тестировать IAM на real AWS account (с tight budget), либо ставить `LS_ENFORCE_IAM=1` в LocalStack (Community частично, Pro — полностью). Никогда не считай зелёный LocalStack → готов к prod без отдельной IAM-проверки.

## AI prompts

> [!example] Setup helper
> "Подготовь docker-compose.yml с LocalStack для retail360 dev окружения. Сервисы: s3, glue, athena, sqs, sts, iam. PERSISTENCE=1. Объясни каждый параметр environment блока."

> [!example] Migration check
> "У меня код на boto3 идёт на LocalStack endpoint http://localhost:4566. Какие изменения нужны для перехода на real AWS? Покажи diff."

## Quiz

См. [[quiz]] — 5 вопросов.

## Anki

См. [[anki|anki.csv]] — 5 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
infra/localstack/docker-compose.yml
infra/localstack/smoke-test.sh
~/.aws/config        # profile [localstack] с endpoint_url
```

## Exit criteria

- [ ] LocalStack запущен, `_localstack/health` показывает все сервисы как `running`.
- [ ] Profile `localstack` работает с `aws s3 ls`.
- [ ] Сделал create-bucket + upload-file + list через CLI.
- [ ] Сделал то же самое через boto3 в Python.
- [ ] Знаешь, какие AWS-сервисы НЕ покрываются Community.

## Spaced repetition

- D1: повторить, какой endpoint и какие dummy creds.
- D7: попробовать LocalStack для текущего урока (Glue/Athena).
- D30: оценить, какой % dev loop'а проходишь без real AWS.
