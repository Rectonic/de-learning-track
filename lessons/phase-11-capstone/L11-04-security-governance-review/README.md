---
lesson_code: L11-04
phase: 11
order: 4
title: Security и governance review
duration_hours: 2
prerequisites: [L09-05, L09-06, L10-04, L11-01]
project: P13
artifacts:
  - sandbox/templates/security-review.md
  - sandbox/templates/threat-model.md
  - sandbox/templates/data-classification.md
  - sandbox/templates/gdpr-runbook.md
tags: [security, governance, gdpr, threat-model, capstone]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> "Это безопасно?" — самый частый вопрос на capstone-defense после "сколько стоит?". Без structured review ответ "use IAM, encrypt everything" — слабый. Threat model + data classification + GDPR runbook = три артефакта, которые показывают что ты думал о security как инженер, не как maybe-tomorrow.

## Outcomes
- Построить **threat model** по STRIDE для своего capstone (5-7 угроз).
- Классифицировать data по чувствительности (PII / PCI / public) и определить access matrix.
- Написать **GDPR runbook** для right-to-erasure с deadlines (≤30 дней).
- Идентифицировать **data residency** и **encryption** требования (at-rest, in-transit, key rotation).
- Защищать security architecture: показывать principle of least privilege, defense-in-depth, observability.

## Prerequisites
- [[L09-05-iam-least-privilege]] — IAM роли для pipelines.
- [[L09-06-secrets-manager-github-oidc]] — secrets + OIDC.
- [[L10-04-openlineage-marquez]] — lineage для PII tracking.
- [[L11-01-requirements-architecture-matrix]] — F7 GDPR + NFR8 PII detection.

## Map к каркасу
- `01_COURSE_MAP.md` → Phase 11 → "Security defense".
- `02_PROJECT_CATALOG.md` → P13.

## Концепт

> [!abstract] Security — не feature, а cross-cutting concern
> Если на capstone-defense ты говоришь "ну тут IAM, тут encryption" — это checkbox-thinking. Senior approach: структурированно показать что ты идентифицировал угрозы, классифицировал data, designed defense-in-depth, и можешь продемонстрировать GDPR-compliance в runtime.

### STRIDE threat modeling

6 категорий угроз:
- **S** poofing identity — кто-то выдаёт себя за authorized user.
- **T** ampering data — кто-то меняет данные without authorization.
- **R** epudiation — actor может отрицать что сделал действие (no audit log).
- **I** nformation disclosure — данные leak unauthorized parties.
- **D** enial of service — система недоступна authorized users.
- **E** levation of privilege — actor получает permissions выше своих.

Per-component table — на каждый component на C4 L2 диаграмме применяй STRIDE.

| Component | S | T | R | I | D | E |
|---|---|---|---|---|---|---|
| S3 buckets | IAM-bound | versioning | CloudTrail | block public + SSE | bucket policy | least-priv |
| MWAA | IAM exec roles | TLS | audit logs | VPC-private | scaling limits | scoped roles |
| Athena | IAM | (read-only) | query logs | result encryption | concurrency | per-WG perms |
| MSK | IAM auth | TLS in-transit | broker logs | encryption at-rest | quota | ACLs |
| Marquez | IAM EC2 + ALB | DB encryption | API logs | private subnet | rate limit | role separation |

### Data classification

Каждая column / dataset в каталог:

| Class | Example | Encryption | Access | Retention | Masking lower envs |
|---|---|---|---|---|---|
| **Public** | aggregated metrics | optional | broad read | ∞ | n/a |
| **Internal** | order amounts, dates | SSE-S3 | role-based | 7 лет | n/a |
| **Confidential** | customer name, address | SSE-KMS | tight ACL | 7 лет (compliance) | hash |
| **Restricted (PII)** | email, phone, SSN, PAN | SSE-KMS + column-level | minimum scope | rule-based | tokenize |

### Defense-in-depth layers

Не одна "стена", а несколько slabs:

```
Network layer:    VPC + subnets + SG + NACL  ← block unwanted reachability
Identity layer:   IAM roles + OIDC + MFA      ← who you are
Authz layer:      resource policies + bucket policy + ACL ← what you can do
Data layer:       encryption at-rest + in-transit + KMS  ← protect data
Audit layer:      CloudTrail + GuardDuty + lineage       ← detect incidents
App layer:        validation + parameterized queries     ← prevent injection
```

### GDPR right-to-erasure (≤30 дней)

Workflow:
1. Receive request (form / email / API).
2. Identify все datasets с user_id (lineage с OpenLineage помогает).
3. Run delete по каждому dataset (Iceberg DELETE).
4. Verify deletion (re-query → 0 rows).
5. Document timestamp + ticket → audit log.
6. Respond to user в legal-required time window.

Backup challenge: hard delete impossible если backup до request. Mitigation: backup retention 30 дней (sync с GDPR window).

### Encryption strategy

| Layer | Choice | Reason |
|---|---|---|
| S3 at-rest | SSE-S3 default + SSE-KMS для restricted | KMS для audit на key usage |
| Athena results | SSE-S3 workgroup-enforced | result has same sensitivity as source |
| MSK at-rest | SSE-KMS | uniform |
| MSK in-transit | TLS only | no plaintext |
| RDS / Postgres | Aurora encryption + TLS | uniform |
| Snapshots | inherit base encryption | |
| KMS key rotation | yearly automatic | best practice baseline |

### IAM least privilege checklist

- ✓ Один IAM role per workload (ingest, transform, observability).
- ✓ Никаких `Resource: "*"` — указывай buckets/tables/topics explicitly.
- ✓ Никаких long-lived AWS keys — OIDC для CI (см. L09-06).
- ✓ Audit roles separate from execute roles.
- ✓ MFA для console users, не для services.
- ✓ Periodic IAM Access Analyzer review.

### Audit trail требования

- **CloudTrail** — все API calls в AWS (90 дней default, лучше long-term S3 archive).
- **VPC Flow Logs** — network traffic для DOS investigation.
- **GuardDuty** — ML-based anomaly detection (cost: $0.50/M events).
- **OpenLineage** — data access path (см. L10-04).
- **Database query logs** — for forensics (be careful с volume).

### PII detection workflow

1. **Initial scan**: AWS Glue DataBrew profile + manual review → tag columns.
2. **Schema-as-code**: PII tags в dbt yaml (`meta.contains_pii: true`).
3. **CI gate**: PR adding column без `pii_classification` field — fail.
4. **Lineage carryforward**: marquez column-level lineage показывает где PII spreads.

## Шаги
1. Заполни `threat-model.md` STRIDE table для всех components C4 L2.
2. `data-classification.md` — таблица для всех datasets с class + encryption + retention.
3. `gdpr-runbook.md` с пошаговым процессом erasure < 30 дней.
4. `security-review.md` — обзорный документ для capstone defense (one-pager).
5. Идентифицируй gaps — что бы ты сделал в Y2 (Vault, RBAC, audit-as-code).

## Interactive scenario

> [!warning] Compliance officer: "Покажи как удалить данные пользователя 'usr-12345'."
> На capstone-defense compliance officer запрашивает live demo. У тебя есть GDPR runbook. Что делаешь?

> [!success]- Разбор
> 1. **Open Marquez** (lineage): "Лinage показывает 7 datasets с user_id: bronze.users, bronze.orders, silver.fct_orders, gold.mart_revenue, etc."
> 2. **Open GDPR runbook**: "Step-by-step process documented. Запускаю script `delete_user.py --user-id usr-12345 --ticket GDPR-2026-04-28`."
> 3. **Demo execution**: "Script делает Iceberg DELETE на всех 7 datasets, audit log в `gdpr_deletions` table, validation re-query."
> 4. **Show validation**: `SELECT COUNT(*) FROM bronze.users WHERE user_id = 'usr-12345'` → 0.
> 5. **Show timing**: "Total runtime 8 минут. SLO 24h, GDPR cap 30 дней."
> 6. **Show backup story**: "Backup retention 30 дней — match с GDPR window. После 30 дней auto-purge backup также."
> 7. **Show audit trail**: "Каждое удаление логируется в `audit.gdpr_deletions` с timestamp, ticket, executor IAM role".
> Defense complete: показал actual implementation, не "будет когда-нибудь".

## AI prompts

> [!example] Threat model facilitation
> "Я опишу component архитектуры. Применяй STRIDE по очереди. Для каждой угрозы предложи 2-3 mitigation. Component 1: <описание>."

> [!example] PII review
> "Вот dbt model SQL с join на customers. Идентифицируй какие колонки PII (email, phone, etc), какие должны быть masked в lower envs, какие нужны для legitimate analytics."

## Quiz
[[quiz]]

## Anki
[[anki]] — deck `DE::Phase11::Security`.

## External repos
[[external-repos]]

## Project artifact
В `retail-360-data-platform`:
- `docs/security/security-review.md` — one-pager для defense.
- `docs/security/threat-model.md` — STRIDE table.
- `docs/security/data-classification.md` — datasets ↔ PII class.
- `docs/security/gdpr-runbook.md` + `scripts/delete_user.py`.
- `docs/security/encryption.md` — KMS keys + rotation policy.

## Exit criteria
- [ ] STRIDE table для ≥8 components.
- [ ] Data classification taxonomy + ≥10 datasets классифицированы.
- [ ] GDPR runbook с numbered steps + SLO.
- [ ] Security one-pager для defense.
- [ ] Encryption strategy для at-rest и in-transit.
- [ ] Live demo gdpr-erasure возможна на sandbox.
- [ ] Identified gaps для Y2.

## Spaced repetition
- **D1:** прочитай чужой threat model (см. external-repos) и сравни с своим.
- **D7:** запусти `delete_user.py` на test пользователе, замерь end-to-end time.
- **D30:** review GuardDuty findings (если AWS account active).
