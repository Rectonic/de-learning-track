# Sandbox — L09-03

## Setup

```bash
brew install terraform
terraform version
```

Скопируй `templates/main.tf` в рабочую директорию.

## Workflow

```bash
cd sandbox/
cp templates/main.tf .

# 1. Init
terraform init

# 2. Format and validate
terraform fmt
terraform validate

# 3. Plan (read carefully)
terraform plan -out=tfplan

# 4. Apply
terraform apply tfplan

# 5. Verify
terraform output raw_bucket
aws s3 ls --profile retail360-dev | grep retail360-raw

# 6. Drift check
terraform plan   # should say: No changes.

# 7. Cleanup
terraform destroy
```

## LocalStack mode (бесплатно)

Раскомментируй `endpoints` блок в provider, закомментируй `profile`. Тогда:

```bash
docker compose -f ../../L09-02-localstack-aws-mocks/sandbox/templates/docker-compose.yml up -d
terraform init && terraform apply
```

Или через wrapper: `pip install terraform-local && tflocal apply`.

## Remote state bootstrap (опционально)

```bash
# В отдельной папке bootstrap/
mkdir bootstrap && cd bootstrap
cp ../templates/backend-bootstrap.tf main.tf
# Замени REPLACE-ACCOUNT-ID на твой account id
sed -i '' "s/REPLACE-ACCOUNT-ID/$(aws sts get-caller-identity --query Account --output text --profile retail360-dev)/" main.tf
terraform init && terraform apply

# Возврат в основной проект
cd .. && cp templates/backend.tf .
sed -i '' "s/REPLACE-ACCOUNT-ID/$(aws sts get-caller-identity --query Account --output text --profile retail360-dev)/" backend.tf
terraform init -migrate-state
```

## Acceptance

- [ ] `terraform plan` показывает 4 ресурса к созданию (bucket + versioning + PAB + encryption + random_id).
- [ ] `terraform apply` успешен, output даёт имя bucket.
- [ ] Bucket виден в `aws s3 ls --profile retail360-dev`.
- [ ] `terraform plan` после apply показывает «No changes».
- [ ] `terraform destroy` чистит ресурсы (no orphans в Console).
- [ ] (Bonus) remote state работает: `terraform.tfstate` в S3, не локально.
