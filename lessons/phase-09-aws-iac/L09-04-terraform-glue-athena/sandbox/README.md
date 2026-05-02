# Sandbox — L09-04

## Setup

Нужны два S3 bucket'а (из L09-03 + ещё один для results):

```hcl
# в main.tf
resource "aws_s3_bucket" "silver"  { bucket = "retail360-silver-${random_id.suffix.hex}" }
resource "aws_s3_bucket" "results" { bucket = "retail360-results-${random_id.suffix.hex}" }
```

```hcl
# variables.tf
variable "silver_bucket"  { type = string }
variable "results_bucket" { type = string }
```

```hcl
# terraform.tfvars
silver_bucket  = "retail360-silver-...."
results_bucket = "retail360-results-...."
```

## Apply

```bash
cd sandbox/
cp templates/*.tf .
terraform init
terraform plan -out=tfplan
terraform apply tfplan
```

## Загрузка тестовых данных

```bash
# Создай тестовые Parquet файлы (используй L04-04 или L07-01 sandbox)
# Партиционирование: order_date=YYYY-MM-DD
aws s3 cp local-parquet/ s3://retail360-silver-XXXX/orders/order_date=2026-04-21/ \
    --recursive --profile retail360-dev
```

## Запуск SQL через CLI

```bash
QID=$(aws athena start-query-execution \
    --query-string "$(cat templates/sample-query.sql)" \
    --work-group "retail360-dev" \
    --profile retail360-dev \
    --query 'QueryExecutionId' --output text)

# wait
aws athena get-query-execution --query-execution-id "$QID" \
    --profile retail360-dev --query 'QueryExecution.Status.State'

# results
aws athena get-query-results --query-execution-id "$QID" --profile retail360-dev
```

## Acceptance

- [ ] Glue DB `retail360` виден: `aws glue get-databases --profile retail360-dev`.
- [ ] Glue Table `orders_silver` зарегистрирована.
- [ ] Athena workgroup `retail360-dev` существует.
- [ ] SQL `start-query-execution` отрабатывает SUCCEEDED.
- [ ] В Console (Athena → Recent queries) видно scan size = размер 7 partitions, а не всего bucket'а.
- [ ] Понимаешь partition projection (без MSCK REPAIR / crawler).
