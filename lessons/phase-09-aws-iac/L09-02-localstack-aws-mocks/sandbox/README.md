# Sandbox — L09-02

## Setup

```bash
docker compose -f templates/docker-compose.yml up -d
docker logs retail360-localstack | grep "Ready"
curl -s http://localhost:4566/_localstack/health | python3 -m json.tool
```

## AWS profile

Добавь в `~/.aws/config`:
```ini
[profile localstack]
region = us-east-1
output = json
endpoint_url = http://localhost:4566
```

В `~/.aws/credentials`:
```ini
[localstack]
aws_access_key_id = test
aws_secret_access_key = test
```

## Smoke test

```bash
chmod +x templates/smoke-test.sh
./templates/smoke-test.sh
```

Должен вывести: health → create bucket → upload → list → download → diff OK → cleanup.

## Python boto3

```python
import boto3

s3 = boto3.client(
    "s3",
    endpoint_url="http://localhost:4566",
    aws_access_key_id="test",
    aws_secret_access_key="test",
    region_name="us-east-1",
)
print(s3.list_buckets())
```

## Acceptance

- [ ] `docker compose ps` → localstack `(healthy)`.
- [ ] `aws s3 ls --profile localstack` работает без ошибок.
- [ ] `smoke-test.sh` отрабатывает до `Done.` без ошибок.
- [ ] Boto3 клиент с endpoint_url возвращает список buckets.
- [ ] Понимаешь, что LocalStack — для dev loop, не для prod fidelity.
