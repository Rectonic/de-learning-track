variable "results_bucket" {
  type        = string
  description = "S3 bucket для Athena query results"
}

resource "aws_athena_workgroup" "retail360" {
  name          = "retail360-dev"
  state         = "ENABLED"
  force_destroy = true

  configuration {
    enforce_workgroup_configuration    = true
    publish_cloudwatch_metrics_enabled = true
    bytes_scanned_cutoff_per_query     = 1073741824 # 1 GB cap per query

    result_configuration {
      output_location = "s3://${var.results_bucket}/athena-results/"

      encryption_configuration {
        encryption_option = "SSE_S3"
      }
    }
  }

  tags = {
    Project = "retail360"
    Env     = "dev"
  }
}

output "athena_workgroup" {
  value = aws_athena_workgroup.retail360.name
}
