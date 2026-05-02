variable "silver_bucket" {
  type        = string
  description = "S3 bucket с silver Parquet partitions"
}

resource "aws_glue_catalog_database" "retail360" {
  name        = "retail360"
  description = "Retail 360 medallion catalog"
}

resource "aws_glue_catalog_table" "orders_silver" {
  name          = "orders_silver"
  database_name = aws_glue_catalog_database.retail360.name
  table_type    = "EXTERNAL_TABLE"

  parameters = {
    EXTERNAL                              = "TRUE"
    classification                        = "parquet"
    "parquet.compression"                 = "SNAPPY"
    "projection.enabled"                  = "true"
    "projection.order_date.type"          = "date"
    "projection.order_date.range"         = "2025-01-01,NOW"
    "projection.order_date.format"        = "yyyy-MM-dd"
    "projection.order_date.interval"      = "1"
    "projection.order_date.interval.unit" = "DAYS"
    "storage.location.template"           = "s3://${var.silver_bucket}/orders/order_date=$${order_date}/"
  }

  partition_keys {
    name = "order_date"
    type = "date"
  }

  storage_descriptor {
    location      = "s3://${var.silver_bucket}/orders/"
    input_format  = "org.apache.hadoop.hive.ql.io.parquet.MapredParquetInputFormat"
    output_format = "org.apache.hadoop.hive.ql.io.parquet.MapredParquetOutputFormat"

    ser_de_info {
      name                  = "parquet"
      serialization_library = "org.apache.hadoop.hive.ql.io.parquet.serde.ParquetHiveSerDe"
    }

    columns {
      name = "order_id"
      type = "string"
    }
    columns {
      name = "user_id"
      type = "string"
    }
    columns {
      name = "country"
      type = "string"
    }
    columns {
      name = "amount"
      type = "double"
    }
    columns {
      name = "ts"
      type = "bigint"
    }
  }
}
