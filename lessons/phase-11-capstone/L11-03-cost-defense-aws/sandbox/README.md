# Sandbox — L11-03

## Goal

Заполнить cost model, deploy budget guardrails, написать FinOps runbook.

## Files

- `cost-model.md` — главный документ, 11 компонентов с pricing.
- `monthly-bill-breakdown.csv` — версия для tools/sheet.
- `cost-guardrails.tf` — AWS Budgets + Anomaly detection + tag enforcement.
- `finops-runbook.md` — quarterly ritual + incident playbooks.

## Walkthrough

### Step 1 — Personalize cost model

Open `cost-model.md`. Все pricing = us-east-1 baseline. Если у тебя другой regional — пройдись по pricing pages AWS:
- [S3 pricing](https://aws.amazon.com/s3/pricing/)
- [Athena pricing](https://aws.amazon.com/athena/pricing/)
- [MSK pricing](https://aws.amazon.com/msk/pricing/)
- [MWAA pricing](https://aws.amazon.com/managed-workflows-for-apache-airflow/pricing/)
- [EMR Serverless pricing](https://aws.amazon.com/emr/serverless/pricing/)

### Step 2 — Adjust volumes для своего capstone
Если volume другой — пересчитай. Если есть calculation в head — sanity check через [AWS Pricing Calculator](https://calculator.aws/).

### Step 3 — Deploy guardrails

```bash
cd sandbox/templates/
terraform init
terraform plan
# review what будет создано
terraform apply  # требует AWS account
```

После apply:
- AWS Budgets dashboard покажет budget tier alerts.
- Cost Anomaly Detection начнёт baseline learning (~ 7 дней).

### Step 4 — Tagging audit

```bash
aws resourcegroupstaggingapi get-resources \
  --tags-per-page 100 \
  --tag-filters Key=Project,Values=retail360 \
  | jq '.ResourceTagMappingList | length'
# должно совпадать с total resources в проекте
```

### Step 5 — Mock CFO defense

Засеки 3 минуты, говори вслух:
1. Top-3 cost components со $$.
2. Каждый — tied к requirement.
3. Tradeoff knob если SLO сдвинуть.
4. Unit economics ($/order vs Snowflake equivalent).
5. Margin от cap (NFR3 $4000) — насколько защищён.

## Acceptance

- [ ] Cost model заполнен ≥10 строк, real prices из current AWS pricing pages.
- [ ] Subtotals по 6 секциям + total + buffer + cap.
- [ ] Unit economics посчитан ($/order, $/query, $/event).
- [ ] Tagging policy документирована (5 required tags).
- [ ] `cost-guardrails.tf` deployable (`terraform validate`).
- [ ] AWS Budgets создан (3 tiers: 50% / 80% / 100%).
- [ ] Cost Anomaly Detection enabled.
- [ ] FinOps runbook содержит quarterly ritual + 5 incident playbooks.
- [ ] Mock CFO defense выполним за 3 минуты.
