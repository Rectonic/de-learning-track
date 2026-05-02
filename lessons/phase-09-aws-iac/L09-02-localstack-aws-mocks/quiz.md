---
quiz_for: L09-02
---

# Quiz — L09-02

> [!question] 1. Какой endpoint у LocalStack и какие dummy credentials?
> Confidence: ___/5
>
> > [!success]- Ответ
> > Endpoint: `http://localhost:4566`. Credentials: любая пара (обычно `test`/`test`). Region: любой (привычно `us-east-1`). LocalStack их игнорирует, но AWS SDK падает без них.

> [!question] 2. Что НЕ покрывает Community Edition LocalStack?
> Confidence: ___/5
>
> > [!success]- Ответ
> > EMR (full), MSK, RDS Postgres, advanced Glue (crawlers), CloudWatch high-fidelity, ECS. Это Pro-only. Также IAM enforcement по умолчанию выключен — LocalStack принимает всё.

> [!question] 3. Чем LocalStack отличается от Moto и MinIO?
> Confidence: ___/5
>
> > [!success]- Ответ
> > - **LocalStack** — Docker-сервер, эмулирует много AWS-сервисов. Нужен для CLI и Terraform.
> > - **Moto** — Python in-process mock (`@mock_aws` decorator). Лучше для unit-тестов, без Docker.
> > - **MinIO** — только S3, но более production-like. Используем в Phase 04 для lakehouse.

> [!question] 4. Почему `terraform apply` зелёный на LocalStack ≠ зелёный на real AWS?
> Confidence: ___/5
>
> > [!success]- Ответ
> > LocalStack Community по умолчанию не enforce IAM. `terraform apply` под LocalStack создаёт ресурсы без проверки policy. Real AWS отклонит operation с insufficient permissions. Решение: IAM тестировать на real account (с budget alarm) или включить `LS_ENFORCE_IAM=1` (limited).

> [!question] 5. Зачем `PERSISTENCE=1` и `volumes: - localstack-data:/var/lib/localstack`?
> Confidence: ___/5
>
> > [!success]- Ответ
> > По умолчанию LocalStack сбрасывает state при `docker compose down`. PERSISTENCE + named volume позволяют сохранить S3 buckets, Glue catalog между restart'ами. Иначе придётся пересоздавать тестовые ресурсы каждый раз.
