# Sandbox — L09-06

## OIDC bootstrap

```hcl
# variables.tf
variable "github_repo"    { type = string }
variable "allowed_branch" { type = string  default = "main" }
```

```bash
cp templates/oidc.tf .
echo 'github_repo = "boriskattakhodjaev/retail-360-data-platform"' > terraform.auto.tfvars
terraform init
terraform plan -out=tfplan
terraform apply tfplan

ROLE_ARN=$(terraform output -raw github_deploy_role_arn)
echo "Use this in workflow: $ROLE_ARN"
```

## Workflow

1. В `.github/workflows/deploy.yml` положи `templates/deploy.yml`.
2. Замени `REPLACE_ACCOUNT_ID` на твой Account ID.
3. Закоммить и запуш на main.
4. Actions → последний run → step «Verify identity» должен показать:
   ```
   "Arn": "arn:aws:sts::123456789012:assumed-role/retail360-github-deploy/GitHubActions"
   ```

## Secret тест

```bash
cp templates/secrets.tf .
terraform apply
# Поставь реальное значение через CLI (не через Terraform!)
aws secretsmanager put-secret-value \
    --secret-id "retail360/dev/postgres/password" \
    --secret-string '{"username":"retail","password":"actual-password-from-1pwd"}' \
    --profile retail360-dev

# Pipeline read
aws secretsmanager get-secret-value \
    --secret-id "retail360/dev/postgres/password" \
    --query SecretString --output text --profile retail360-dev
```

## Acceptance

- [ ] OIDC provider создан, виден в `aws iam list-open-id-connect-providers`.
- [ ] Deploy role существует, trust policy содержит твой repo + main.
- [ ] Workflow на push в main успешно делает `aws sts get-caller-identity` через OIDC.
- [ ] **Никаких** `AWS_ACCESS_KEY_ID` в GitHub Secrets для этого workflow.
- [ ] (Bonus) Secret создан, retrieved через CLI с правильной ролью.
- [ ] Понимаешь cost: $0.40/secret/мес × N секретов.
