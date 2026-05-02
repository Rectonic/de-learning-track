# Sandbox — L09-01

## Setup

1. Установи AWS CLI v2:
   ```bash
   brew install awscli  # macOS
   aws --version
   ```

2. Создай named profile:
   ```bash
   aws configure --profile retail360-dev
   ```

3. Проверка:
   ```bash
   aws sts get-caller-identity --profile retail360-dev
   ```

## Budget alarm

1. Замени `REPLACE_WITH_YOUR_EMAIL@example.com` в `templates/budget-notifications.json`.

2. Создай budget:
   ```bash
   ACCOUNT=$(aws sts get-caller-identity --query Account --output text --profile retail360-dev)
   aws budgets create-budget \
       --account-id "$ACCOUNT" \
       --budget file://templates/budget-alarm.json \
       --notifications-with-subscribers file://templates/budget-notifications.json \
       --profile retail360-dev
   ```

3. В Console → Billing → Budgets → проверь, что budget «retail360-monthly-cap» создан.

4. Подтверди email в SNS notification.

## Cost Explorer

```bash
# Только проверь что enabled (заходи в консоль один раз)
aws ce get-cost-and-usage \
    --time-period Start=$(date -v-7d +%Y-%m-%d),End=$(date +%Y-%m-%d) \
    --granularity DAILY \
    --metrics UnblendedCost \
    --profile retail360-dev
```

## Acceptance

- [ ] MFA включён на root.
- [ ] IAM admin user `boris-admin` создан, ключи в `~/.aws/credentials`.
- [ ] `aws sts get-caller-identity --profile retail360-dev` возвращает твой Account.
- [ ] Budget «retail360-monthly-cap» виден в Console и shows $0 spend.
- [ ] Email от AWS budget notification получен и подтверждён.
- [ ] Cost Explorer enabled (видно historical spend в Console).
