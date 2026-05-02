variable "github_repo" {
  type        = string
  description = "OWNER/REPO формат, e.g. boriskattakhodjaev/retail-360-data-platform"
}

variable "allowed_branch" {
  type        = string
  default     = "main"
  description = "Branch имя для OIDC trust policy"
}

# Получаем thumbprint GitHub OIDC issuer'а
data "tls_certificate" "github" {
  url = "https://token.actions.githubusercontent.com/.well-known/openid-configuration"
}

resource "aws_iam_openid_connect_provider" "github" {
  url             = "https://token.actions.githubusercontent.com"
  client_id_list  = ["sts.amazonaws.com"]
  thumbprint_list = [data.tls_certificate.github.certificates[0].sha1_fingerprint]
  tags = {
    Project = "retail360"
    Purpose = "github-actions-oidc"
  }
}

data "aws_iam_policy_document" "github_assume" {
  statement {
    effect  = "Allow"
    actions = ["sts:AssumeRoleWithWebIdentity"]

    principals {
      type        = "Federated"
      identifiers = [aws_iam_openid_connect_provider.github.arn]
    }

    condition {
      test     = "StringEquals"
      variable = "token.actions.githubusercontent.com:aud"
      values   = ["sts.amazonaws.com"]
    }

    condition {
      test     = "StringLike"
      variable = "token.actions.githubusercontent.com:sub"
      values   = ["repo:${var.github_repo}:ref:refs/heads/${var.allowed_branch}"]
    }
  }
}

resource "aws_iam_role" "github_deploy" {
  name               = "retail360-github-deploy"
  assume_role_policy = data.aws_iam_policy_document.github_assume.json

  tags = {
    Project = "retail360"
    Purpose = "github-actions-deploy"
  }
}

# Минимальные permissions для terraform apply (S3 + DynamoDB lock + Glue/Athena create)
data "aws_iam_policy_document" "deploy_min" {
  statement {
    sid    = "TfStateBackend"
    effect = "Allow"
    actions = [
      "s3:GetObject",
      "s3:PutObject",
      "s3:ListBucket",
      "s3:DeleteObject"
    ]
    resources = [
      "arn:aws:s3:::retail360-tfstate-*",
      "arn:aws:s3:::retail360-tfstate-*/*"
    ]
  }

  statement {
    sid    = "TfLock"
    effect = "Allow"
    actions = [
      "dynamodb:GetItem",
      "dynamodb:PutItem",
      "dynamodb:DeleteItem",
      "dynamodb:DescribeTable"
    ]
    resources = ["arn:aws:dynamodb:*:*:table/retail360-tflock"]
  }

  # ... другие statements (S3 buckets manage, Glue/Athena create) — добавляются по мере нужды
}

resource "aws_iam_policy" "deploy_min" {
  name   = "retail360-github-deploy-min"
  policy = data.aws_iam_policy_document.deploy_min.json
}

resource "aws_iam_role_policy_attachment" "deploy_min" {
  role       = aws_iam_role.github_deploy.name
  policy_arn = aws_iam_policy.deploy_min.arn
}

output "github_deploy_role_arn" {
  value       = aws_iam_role.github_deploy.arn
  description = "ARN для использования в .github/workflows/*.yml role-to-assume"
}
