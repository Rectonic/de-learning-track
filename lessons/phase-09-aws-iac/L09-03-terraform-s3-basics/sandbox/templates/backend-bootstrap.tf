# Bootstrap stack: создаёт bucket + DynamoDB для remote tfstate.
# Запускается ОДИН раз с local backend. После apply — добавь backend "s3" block в main.tf
# и сделай terraform init -migrate-state в основном проекте.
#
# Этот файл живёт ОТДЕЛЬНО в infra/terraform/bootstrap/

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

resource "aws_s3_bucket" "tfstate" {
  bucket = "retail360-tfstate-REPLACE-ACCOUNT-ID"
  tags   = { Purpose = "terraform-state" }
}

resource "aws_s3_bucket_versioning" "tfstate" {
  bucket = aws_s3_bucket.tfstate.id
  versioning_configuration { status = "Enabled" }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "tfstate" {
  bucket = aws_s3_bucket.tfstate.id
  rule {
    apply_server_side_encryption_by_default { sse_algorithm = "AES256" }
  }
}

resource "aws_s3_bucket_public_access_block" "tfstate" {
  bucket                  = aws_s3_bucket.tfstate.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_dynamodb_table" "tflock" {
  name         = "retail360-tflock"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "LockID"
  attribute {
    name = "LockID"
    type = "S"
  }
  tags = { Purpose = "terraform-lock" }
}
