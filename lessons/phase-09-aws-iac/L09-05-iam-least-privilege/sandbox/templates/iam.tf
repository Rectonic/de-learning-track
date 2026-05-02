variable "raw_bucket_arn" {
  type        = string
  description = "ARN raw bucket"
}

variable "silver_bucket_arn" {
  type        = string
  description = "ARN silver bucket"
}

# Trust policy: Glue service может assume role
data "aws_iam_policy_document" "pipeline_assume" {
  statement {
    sid     = "AllowGlueAssume"
    effect  = "Allow"
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["glue.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "pipeline" {
  name               = "retail360-pipeline"
  assume_role_policy = data.aws_iam_policy_document.pipeline_assume.json
  tags = {
    Project = "retail360"
    Layer   = "pipeline"
  }
}

# Inline pipeline permissions
data "aws_iam_policy_document" "pipeline_perms" {
  statement {
    sid    = "ReadRaw"
    effect = "Allow"
    actions = [
      "s3:GetObject",
      "s3:ListBucket"
    ]
    resources = [
      var.raw_bucket_arn,
      "${var.raw_bucket_arn}/*"
    ]
  }

  statement {
    sid    = "WriteSilver"
    effect = "Allow"
    actions = [
      "s3:PutObject",
      "s3:DeleteObject",
      "s3:ListBucket",
      "s3:GetObject"
    ]
    resources = [
      var.silver_bucket_arn,
      "${var.silver_bucket_arn}/*"
    ]
  }

  statement {
    sid    = "ForceEncryption"
    effect = "Deny"
    actions = ["s3:PutObject"]
    resources = ["${var.silver_bucket_arn}/*"]
    condition {
      test     = "StringNotEquals"
      variable = "s3:x-amz-server-side-encryption"
      values   = ["AES256"]
    }
  }

  statement {
    sid    = "GlueCatalogRead"
    effect = "Allow"
    actions = [
      "glue:GetDatabase",
      "glue:GetDatabases",
      "glue:GetTable",
      "glue:GetTables",
      "glue:GetPartition",
      "glue:GetPartitions"
    ]
    resources = ["*"] # Glue read-only API не поддерживает per-resource scope
  }

  statement {
    sid    = "CloudWatchLogs"
    effect = "Allow"
    actions = [
      "logs:CreateLogStream",
      "logs:PutLogEvents",
      "logs:CreateLogGroup"
    ]
    resources = ["arn:aws:logs:*:*:log-group:/aws/glue/*"]
  }
}

resource "aws_iam_policy" "pipeline" {
  name   = "retail360-pipeline-policy"
  policy = data.aws_iam_policy_document.pipeline_perms.json
}

resource "aws_iam_role_policy_attachment" "pipeline" {
  role       = aws_iam_role.pipeline.name
  policy_arn = aws_iam_policy.pipeline.arn
}

output "pipeline_role_arn" {
  value = aws_iam_role.pipeline.arn
}
