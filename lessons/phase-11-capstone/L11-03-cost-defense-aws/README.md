---
lesson_code: L11-03
phase: 11
order: 3
title: Cost defense на AWS
duration_hours: 2
prerequisites: [L09-07, L11-01, L11-02]
project: P13
artifacts:
  - sandbox/templates/cost-model.md
  - sandbox/templates/monthly-bill-breakdown.csv
  - sandbox/templates/cost-guardrails.tf
  - sandbox/templates/finops-runbook.md
tags: [cost, finops, aws, capstone, defense]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Capstone defense спросит "сколько это стоит?". Без числа в долларах ответ "не знаю, посмотрю CloudWatch" — провал. Senior DE — это инженер, который **знает unit economics своей платформы** и может объяснить tradeoffs cost vs perf vs reliability. Этот урок — calc model на 1 страницу A4, которую ты можешь защищать.

## Outcomes
- Построить cost model для capstone: per-component breakdown в $/мес.
- Различать **fixed cost** (always-on) vs **variable cost** (per-event/query).
- Идентифицировать "сanaries" — компоненты, которые могут вырваться в 10× costs (NAT Gateway, cross-region transfer).
- Настроить cost guardrails: AWS Budgets + per-tag alarms + dashboard.
- Защищать unit economics: $/order processed, $/active user, $/query.

## Prerequisites
- [[L09-07-s3-lifecycle-cost]] — S3 storage классы и pricing.
- [[L11-01-requirements-architecture-matrix]] — components matrix.
- [[L11-02-adr-practice]] — обоснованные выборы для cost vs alternatives.

## Map к каркасу
- `01_COURSE_MAP.md` → Phase 11 → "Defending economics".
- `02_PROJECT_CATALOG.md` → P13.

## Концепт

> [!abstract] Cost model — это не AWS bill, это hypothesis
> AWS bill показывает что **уже потратил**. Cost model — что **должно стоить** при типичной нагрузке. Разница между ними — debugging задача.

### Структура cost model

| Component | Type | Driver | Unit cost | Monthly volume | Monthly $ |
|---|---|---|---|---|---|
| S3 storage (raw + silver + gold) | variable | GB-month | $0.023 | 5000 GB | $115 |
| S3 GET requests | variable | per 1000 | $0.0004 | 50M | $20 |
| Athena scans | variable | per TB scanned | $5 | 80 TB | $400 |
| EMR Serverless | variable | per worker-hour | $0.052 | 1500 worker-hr | $78 |
| MWAA Small | fixed | per hour | $0.49 | 730 | $360 |
| MSK Serverless | mixed | base $0.75/h + ingress $0.10/GB | mixed | mixed | $200 |
| Marquez (EC2 t3.medium) | fixed | per hour | $0.042 | 730 | $31 |
| NAT Gateway | fixed | per hour + GB | $0.045 + $0.045/GB | 730 + 200GB | $42 |
| Secrets Manager | fixed | per secret | $0.40 | 12 | $5 |
| CloudWatch Logs ingestion | variable | per GB | $0.50 | 20 GB | $10 |
| Data transfer cross-AZ | variable | per GB | $0.01 | 500 GB | $5 |
| **Total estimated** | | | | | **$1266** |
| Buffer 30% (over-runs) | | | | | $380 |
| **Budget cap** | | | | | **$1646** |

NFR3 был $4000/мес — мы на 41% от cap. Готовы к defense "почему так дёшево?": Athena pay-per-query > Snowflake $$$, no always-on warehouse.

### Fixed vs Variable

**Fixed cost = always-on services**:
- MWAA, Marquez VM, NAT Gateway, Secrets Manager.
- Платишь даже если ничего не работает.
- Optimize: shrink size (MWAA Small vs Medium), shutdown в нерабочее (Marquez VM).

**Variable cost = per-event/query**:
- Athena scans, EMR Serverless workers, S3 requests.
- Платишь по факту использования.
- Optimize: меньше scan (partition pruning), меньше data (compress, partition design), меньше jobs (incremental).

**Mixed**:
- MSK Serverless: base hourly + per-GB ingress.

### Cost canaries — что может вырваться в 10×

| Canary | Why dangerous | Mitigation |
|---|---|---|
| **NAT Gateway** | $32/мес idle + $0.045/GB egress; cross-AZ multiplier | VPC endpoints для S3 + DynamoDB; single AZ NAT для dev |
| **Cross-region transfer** | $0.02/GB; backup replication multiplies | Single region; replicate только marts |
| **Athena scan на unpartitioned table** | $5/TB × full scan может быть TB | `bytes_scanned_cutoff` + partition projection + dbt tests |
| **CloudWatch Logs retention forever** | $0.03/GB-month forever | Lifecycle to S3 IA после 30 дней |
| **EMR EC2 forgotten cluster** | $200/день idle | Auto-terminate idle; cost alarms per-cluster |
| **Snapshots без expiration** | Iceberg snapshots могут double storage | Snapshot retention 7 дней |
| **DynamoDB on-demand под нагрузкой** | $1.25/M writes — хайпит на бурсте | Switch на provisioned + autoscaling |
| **S3 Versioning + delete markers** | Storage growing 2× для каждого update | Lifecycle expire noncurrent versions |

### Tagging discipline

Без тэгов cost breakdown — guess. Required tags на каждый ресурс:
- `Project=retail360`
- `Environment={dev,staging,prod}`
- `Component={ingestion,transform,storage,orchestration,monitoring}`
- `Owner={team-or-person}`
- `CostCenter=engineering`

Cost Explorer + Cost Allocation Tags → group_by tag → per-component bill.

### Unit economics — главный finops metric

Total $/мес — boring number. **$/business-event** — то что бизнес понимает:
- $/order processed (total cost / orders processed/мес).
- $/active user (total cost / DAU).
- $/query (total cost / queries served).

Defense: "1 заказ обходится в $0.005 платформенных costs. Если volume вырастет 10× — мы scale linear до ~$10k/мес. Snowflake equivalent — $25k/мес".

### AWS Budgets

3 уровня:
1. **Warning at 50% of cap** → email DE team.
2. **Alert at 80%** → Slack #data-alerts.
3. **Block at 100%** → IAM SCP блокирует expensive services (опасно для prod, использовать в dev only).

```hcl
resource "aws_budgets_budget" "retail360" {
  name              = "retail360-monthly"
  budget_type       = "COST"
  limit_amount      = "1700"
  limit_unit        = "USD"
  time_unit         = "MONTHLY"
  cost_filter {
    name   = "TagKeyValue"
    values = ["Project$retail360"]
  }
  notification {
    comparison_operator        = "GREATER_THAN"
    threshold                  = 50
    threshold_type             = "PERCENTAGE"
    notification_type          = "ACTUAL"
    subscriber_email_addresses = ["data-team@example.com"]
  }
  notification {
    comparison_operator        = "GREATER_THAN"
    threshold                  = 80
    threshold_type             = "PERCENTAGE"
    notification_type          = "FORECASTED"
    subscriber_sns_topic_arns  = [aws_sns_topic.cost_alerts.arn]
  }
}
```

### Quarterly cost review ritual

Каждый Q:
1. Compare actual vs model. >20% drift → investigate.
2. Identify top-3 cost-growing resources.
3. Identify top-3 underused resources (utilization < 30%).
4. Update cost model для следующего Q.

Без ritual — costs растут silently и проявляются как surprise в бюджете.

## Шаги
1. **Заполни cost model** для своего capstone в `cost-model.md`.
2. **Bill breakdown** в `monthly-bill-breakdown.csv` — symbolic numbers, но осмысленные.
3. **Tagging policy** — описать в `cost-model.md` обязательные tags.
4. **Guardrails** — `cost-guardrails.tf` Terraform с AWS Budgets + SNS.
5. **Unit economics** — посчитай $/order и $/query baselines.
6. **Runbook** — `finops-runbook.md` "что делать если bill вырос 30%".

## Interactive scenario

> [!warning] CFO: "Это не стоит $1700/мес?"
> Capstone defense, на ревью CFO. У него один вопрос: "Покажи конкретно за что мы платим, и где можно срезать?"

> [!success]- Разбор
> 1. **Открой cost model**: "Вот breakdown по 11 компонентам. Top-3 cost: Athena $400, MWAA $360, MSK $200 — это 75% bill."
> 2. **Justify top-3 by NFR**: "Athena заменяет Snowflake $2500. MWAA Small — minimum tier для NFR1 freshness 6h SLO. MSK обеспечивает F4 fraud realtime stream".
> 3. **Show optimization knobs**: "Если бизнес готов сдвинуть NFR2 fraud latency с 5min до 30min, можем switch со streaming на mini-batch и срезать MSK + EMR streaming = ~$300 экономии. Ниже какого SLO готовы пойти?"
> 4. **Unit economics**: "$0.005 per order, $0.04 per query. Snowflake equivalent — $0.012/order, $0.10/query."
> 5. **Triggers**: "Если cost bumps до $2500 в течение 3 мес — revisit ADR-0011 (Snowflake может стать competitive)".

## AI prompts

> [!example] Bill breakdown sanity check
> "Вот мой cost model. Для каждой строки скажи: реалистично ли price, не упустил ли скрытые ($X для Y услуги в US-East-1, проверь по AWS pricing page текущим)?"

> [!example] Optimization brainstorm
> "Cap $1700, фактически $1500. Я хочу buffer 30% не съедать. Идентифицируй 5 quick-wins (-$50/мес каждый) и 3 longer-term (-$200/мес каждый)."

## Quiz
[[quiz]]

## Anki
[[anki]] — deck `DE::Phase11::FinOps`.

## External repos
[[external-repos]]

## Project artifact
В `retail-360-data-platform`:
- `docs/finops/cost-model.md`
- `docs/finops/monthly-bill-breakdown.csv` (template + last 3 mo actuals)
- `infra/terraform/budgets.tf`
- `docs/runbooks/finops-runbook.md`

## Exit criteria
- [ ] Cost model заполнен ≥10 строк, каждая с unit cost + volume.
- [ ] Tagging policy документирована (минимум 5 required tags).
- [ ] AWS Budgets с 3-tier alerts задеплоен (Terraform).
- [ ] $/order или $/query unit economics посчитан.
- [ ] FinOps runbook описывает quarterly ritual.
- [ ] Cost canaries identified (≥5).

## Spaced repetition
- **D1:** запусти Cost Explorer на твоём AWS (или sandbox), сравни actual с model.
- **D7:** идентифицируй top-1 forgotten cost (resource без тегов) — добавь tags.
- **D30:** quarterly review — actual vs model, что surprised.
