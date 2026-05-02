# L11-03 — cost guardrails: AWS Budgets + SNS alarms + tagging enforcement.

variable "budget_cap_usd" {
  type        = number
  default     = 3075
  description = "Defendable cap from cost-model.md"
}

variable "alert_emails" {
  type    = list(string)
  default = ["data-team@example.com"]
}

variable "slack_webhook_arn" {
  type        = string
  description = "SNS topic ARN that fans out to Slack"
}

resource "aws_budgets_budget" "retail360_monthly" {
  name              = "retail360-monthly"
  budget_type       = "COST"
  limit_amount      = tostring(var.budget_cap_usd)
  limit_unit        = "USD"
  time_unit         = "MONTHLY"

  cost_filter {
    name   = "TagKeyValue"
    values = ["user:Project$retail360"]
  }

  # Tier 1 — 50% actual spend → email warning
  notification {
    comparison_operator        = "GREATER_THAN"
    threshold                  = 50
    threshold_type             = "PERCENTAGE"
    notification_type          = "ACTUAL"
    subscriber_email_addresses = var.alert_emails
  }

  # Tier 2 — 80% forecasted → SNS to Slack
  notification {
    comparison_operator       = "GREATER_THAN"
    threshold                 = 80
    threshold_type            = "PERCENTAGE"
    notification_type         = "FORECASTED"
    subscriber_sns_topic_arns = [var.slack_webhook_arn]
  }

  # Tier 3 — 100% actual → escalate
  notification {
    comparison_operator        = "GREATER_THAN"
    threshold                  = 100
    threshold_type             = "PERCENTAGE"
    notification_type          = "ACTUAL"
    subscriber_email_addresses = var.alert_emails
    subscriber_sns_topic_arns  = [var.slack_webhook_arn]
  }
}

# Per-component budgets для top-3 cost drivers
resource "aws_budgets_budget" "athena" {
  name              = "retail360-athena"
  budget_type       = "COST"
  limit_amount      = "500"
  limit_unit        = "USD"
  time_unit         = "MONTHLY"

  cost_filter {
    name   = "Service"
    values = ["Amazon Athena"]
  }

  notification {
    comparison_operator        = "GREATER_THAN"
    threshold                  = 80
    threshold_type             = "PERCENTAGE"
    notification_type          = "ACTUAL"
    subscriber_email_addresses = var.alert_emails
  }
}

resource "aws_budgets_budget" "msk" {
  name              = "retail360-msk"
  budget_type       = "COST"
  limit_amount      = "850"
  limit_unit        = "USD"
  time_unit         = "MONTHLY"

  cost_filter {
    name   = "Service"
    values = ["Amazon Managed Streaming for Apache Kafka"]
  }

  notification {
    comparison_operator        = "GREATER_THAN"
    threshold                  = 80
    threshold_type             = "PERCENTAGE"
    notification_type          = "FORECASTED"
    subscriber_email_addresses = var.alert_emails
  }
}

# Tag policy enforcement (через AWS Organizations Service Control Policies — out-of-scope для single-account)
# Inline AWS Config rule = соответствует наличию required tags

resource "aws_config_config_rule" "required_tags" {
  name = "retail360-required-tags"

  source {
    owner             = "AWS"
    source_identifier = "REQUIRED_TAGS"
  }

  input_parameters = jsonencode({
    tag1Key   = "Project"
    tag2Key   = "Environment"
    tag3Key   = "Component"
    tag4Key   = "Owner"
    tag5Key   = "CostCenter"
  })

  scope {
    compliance_resource_types = [
      "AWS::S3::Bucket",
      "AWS::EC2::Instance",
      "AWS::Lambda::Function",
      "AWS::RDS::DBInstance",
      "AWS::DynamoDB::Table",
    ]
  }
}

# Cost anomaly detection (built-in ML)
resource "aws_ce_anomaly_monitor" "retail360" {
  name              = "retail360-anomaly-monitor"
  monitor_type      = "DIMENSIONAL"
  monitor_dimension = "SERVICE"
}

resource "aws_ce_anomaly_subscription" "retail360" {
  name      = "retail360-anomaly-sub"
  threshold_expression {
    dimension {
      key           = "ANOMALY_TOTAL_IMPACT_ABSOLUTE"
      values        = ["100"]
      match_options = ["GREATER_THAN_OR_EQUAL"]
    }
  }
  frequency = "DAILY"

  monitor_arn_list = [aws_ce_anomaly_monitor.retail360.arn]

  subscriber {
    type    = "EMAIL"
    address = var.alert_emails[0]
  }
}
