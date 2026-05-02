# Sandbox — L09-05

## Setup

В `sandbox/` — поверх инфры из L09-03 (raw + silver buckets).

```hcl
# variables.tf
variable "raw_bucket_arn"    { type = string }
variable "silver_bucket_arn" { type = string }
```

```bash
cp templates/iam.tf .
terraform init
terraform plan -out=tfplan
terraform apply tfplan
```

## Тесты IAM (simulate)

```bash
ROLE_ARN=$(terraform output -raw pipeline_role_arn)

# Должно: allow
aws iam simulate-principal-policy \
    --policy-source-arn "$ROLE_ARN" \
    --action-names s3:GetObject \
    --resource-arns "$RAW_BUCKET_ARN/orders/test.parquet" \
    --profile retail360-dev

# Должно: deny  (другой bucket не из allow scope)
aws iam simulate-principal-policy \
    --policy-source-arn "$ROLE_ARN" \
    --action-names s3:GetObject \
    --resource-arns "arn:aws:s3:::not-our-bucket/x" \
    --profile retail360-dev

# Должно: deny  (PutObject без encryption)
aws iam simulate-principal-policy \
    --policy-source-arn "$ROLE_ARN" \
    --action-names s3:PutObject \
    --resource-arns "$SILVER_BUCKET_ARN/orders/x.parquet" \
    --profile retail360-dev
# (без правильного context — encryption header — будет Deny)
```

## ADR

Скопируй `templates/policy-adr.md` в `adr/0011-pipeline-iam-scope.md` твоего проекта retail-360-data-platform.

## Acceptance

- [ ] `terraform apply` создаёт role + policy + attachment.
- [ ] Simulate-policy подтверждает allow на raw GetObject.
- [ ] Simulate-policy подтверждает deny на чужой bucket.
- [ ] ADR-0011 присутствует в проекте, заполнен своими данными.
- [ ] `tfsec` (или `checkov`) пройден без HIGH severity findings.
