# Sandbox — L09-07

## Setup

Поверх инфры из L09-03 (raw bucket уже есть).

```hcl
# variables.tf
variable "raw_bucket_id" { type = string }
```

```bash
cp templates/lifecycle.tf .
echo "raw_bucket_id = \"$(terraform output -raw raw_bucket)\"" > terraform.auto.tfvars
terraform plan -out=tfplan
terraform apply tfplan
```

## Тесты

```bash
# Verify rules applied
aws s3api get-bucket-lifecycle-configuration \
    --bucket "$RAW_BUCKET" --profile retail360-dev

# Check incomplete multipart uploads (должно быть пусто)
aws s3api list-multipart-uploads \
    --bucket "$RAW_BUCKET" --profile retail360-dev

# Создай тестовый файл и положи (с возрастом 0)
echo "test" > /tmp/test.txt
aws s3 cp /tmp/test.txt "s3://$RAW_BUCKET/test.txt" --profile retail360-dev

# Storage class в metadata
aws s3api head-object \
    --bucket "$RAW_BUCKET" --key test.txt \
    --profile retail360-dev | grep StorageClass
```

## Cost estimate

Скопируй `templates/cost-estimate.md` в `docs/cost/` твоего проекта retail-360-data-platform. Заполни своими volumes.

```bash
# Узнать текущий size bucket'а
aws s3 ls "s3://$RAW_BUCKET" --recursive --summarize --human-readable \
    --profile retail360-dev | tail -3
```

## Cost Explorer

```bash
# Spend по сервисам за последние 30 дней
aws ce get-cost-and-usage \
    --time-period Start=$(date -v-30d +%Y-%m-%d),End=$(date +%Y-%m-%d) \
    --granularity MONTHLY \
    --metrics UnblendedCost \
    --group-by Type=DIMENSION,Key=SERVICE \
    --profile retail360-dev
```

## Acceptance

- [ ] Lifecycle config применён, видно через `get-bucket-lifecycle-configuration`.
- [ ] 3 правила (tier, abort multipart, noncurrent versions) активны.
- [ ] Cost estimate заполнен своими данными в `docs/cost/cost-estimate.md`.
- [ ] Понимаешь min storage duration (Glacier 90d, Deep Archive 180d).
- [ ] Можешь объяснить, почему `versioning + Iceberg` без noncurrent expiration → cost spike.
