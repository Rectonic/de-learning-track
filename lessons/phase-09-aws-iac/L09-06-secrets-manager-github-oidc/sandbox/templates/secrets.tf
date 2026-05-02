resource "aws_secretsmanager_secret" "db_password" {
  name                    = "retail360/dev/postgres/password"
  description             = "Postgres password для retail360 dev"
  recovery_window_in_days = 7

  tags = {
    Project = "retail360"
    Env     = "dev"
  }
}

resource "aws_secretsmanager_secret_version" "db_password" {
  secret_id = aws_secretsmanager_secret.db_password.id
  secret_string = jsonencode({
    username = "retail"
    password = "REPLACE_VIA_CLI"
  })

  lifecycle {
    ignore_changes = [secret_string]
  }
}

# Read-only access для pipeline role (из L09-05)
data "aws_iam_policy_document" "secrets_read" {
  statement {
    sid    = "ReadOwnSecrets"
    effect = "Allow"
    actions = [
      "secretsmanager:GetSecretValue",
      "secretsmanager:DescribeSecret"
    ]
    resources = ["arn:aws:secretsmanager:*:*:secret:retail360/*"]
  }
}

resource "aws_iam_policy" "secrets_read" {
  name   = "retail360-secrets-read"
  policy = data.aws_iam_policy_document.secrets_read.json
}

# Прикрепи к pipeline role из L09-05
# resource "aws_iam_role_policy_attachment" "pipeline_secrets" {
#   role       = aws_iam_role.pipeline.name
#   policy_arn = aws_iam_policy.secrets_read.arn
# }
