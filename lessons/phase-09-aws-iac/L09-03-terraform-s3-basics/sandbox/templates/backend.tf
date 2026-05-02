# Добавь этот block в main.tf только ПОСЛЕ запуска bootstrap stack.
# Затем: terraform init -migrate-state

terraform {
  backend "s3" {
    bucket         = "retail360-tfstate-REPLACE-ACCOUNT-ID"
    key            = "envs/dev/main.tfstate"
    region         = "us-east-1"
    dynamodb_table = "retail360-tflock"
    encrypt        = true
    profile        = "retail360-dev"
  }
}
