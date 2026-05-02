terraform {
  required_version = ">= 1.6"
  required_providers {
    aws    = { source = "hashicorp/aws", version = "~> 5.40" }
    random = { source = "hashicorp/random", version = "~> 3.6" }
  }
}

# Замени profile на свой; для LocalStack — раскомментируй endpoints блок.
provider "aws" {
  profile = "retail360-dev"
  region  = "us-east-1"

  # --- LocalStack mode (uncomment + comment profile above) ---
  # access_key                  = "test"
  # secret_key                  = "test"
  # skip_credentials_validation = true
  # skip_requesting_account_id  = true
  # s3_use_path_style           = true
  # endpoints {
  #   s3       = "http://localhost:4566"
  #   dynamodb = "http://localhost:4566"
  #   sts      = "http://localhost:4566"
  # }
}

resource "random_id" "suffix" {
  byte_length = 4
}

locals {
  bucket_name = "retail360-raw-${random_id.suffix.hex}"
  tags = {
    Project = "retail360"
    Layer   = "raw"
    Owner   = "boris"
    ManagedBy = "terraform"
  }
}

resource "aws_s3_bucket" "raw" {
  bucket = local.bucket_name
  tags   = local.tags
}

resource "aws_s3_bucket_versioning" "raw" {
  bucket = aws_s3_bucket.raw.id
  versioning_configuration {
    status = "Enabled"
  }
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
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

output "raw_bucket" {
  value       = aws_s3_bucket.raw.id
  description = "Имя созданного S3 bucket"
}

output "raw_bucket_arn" {
  value = aws_s3_bucket.raw.arn
}
