# Quiz — L11-04

> Confidence до: __/5  →  после: __/5

> [!question] 1. Что такое STRIDE и зачем нужен в capstone?

> [!success]- Ответ
> STRIDE = таксономия 6 категорий threats:
> - **S** poofing identity
> - **T** ampering data
> - **R** epudiation (нет audit log)
> - **I** nformation disclosure
> - **D** enial of service
> - **E** levation of privilege
> Применяешь к каждому component архитектуры → получаешь structured threat model. На defense это показывает что ты думал systematic, а не просто "use IAM".

> [!question] 2. Чем отличается Public / Internal / Confidential / Restricted?
> Дай пример datasets для каждого.

> [!success]- Ответ
> - **Public**: aggregated metrics для marketing dashboard. Low/no encryption needed, broad access.
> - **Internal**: order amounts, dates, product SKUs. Default encryption, role-based access, не для outsiders.
> - **Confidential**: customer name, address, business deals. SSE-KMS, tight ACL, masking в lower envs.
> - **Restricted (PII)**: email, phone, SSN, payment card numbers. SSE-KMS + column-level encryption, minimum scope, tokenize/hash в dev/staging.
> Без classification — невозможно applied right protection.

> [!question] 3. GDPR right-to-erasure: 5 шагов workflow.

> [!success]- Ответ
> 1. **Receive request** через legal-approved channel (form/API/email).
> 2. **Identify datasets** с user_id (lineage Marquez/OpenLineage поможет — column-level если есть).
> 3. **Execute delete** на каждом dataset (Iceberg DELETE для silver/gold + backup window for raw).
> 4. **Verify**: re-query each dataset → 0 rows for user_id.
> 5. **Document & respond**: audit log + reply to user в legal-required time window (≤30 дней).
> Дополнительно: backup retention sync с GDPR window (e.g., 30 дней).

> [!question] 4. Что такое defense-in-depth?
> Назови 5 layers.

> [!success]- Ответ
> Не одна "стена", а несколько slabs — каждый перехватывает другой класс угроз:
> 1. **Network**: VPC + subnets + Security Groups + NACL — block reachability.
> 2. **Identity**: IAM + OIDC + MFA — кто ты есть.
> 3. **Authorization**: resource policies + bucket policies + ACLs — что тебе разрешено.
> 4. **Data**: encryption at-rest + in-transit + KMS — protect data самой.
> 5. **Audit**: CloudTrail + GuardDuty + lineage — detect incidents.
> 6. **App**: validation + parameterized queries — prevent injection.
> Single-layer security = single-point-of-failure.

> [!question] 5. Compliance officer: "Покажи как удалить данные usr-12345". Что нужно показать?

> [!success]- Ответ
> 1. Lineage UI с 7 datasets containing user_id (Marquez).
> 2. GDPR runbook документ (numbered steps).
> 3. Live execution: `python delete_user.py --user-id usr-12345 --ticket GDPR-X`.
> 4. Validation: re-query → 0 rows.
> 5. Audit log entry в `audit.gdpr_deletions` table.
> 6. Timing: end-to-end < 30 минут (SLO < 24h).
> 7. Backup story: retention sync с 30-day window.
> Defense — actual implementation, не "будет когда-нибудь".

> [!question] 6. Назови 3 IAM least-privilege антипаттерна.

> [!success]- Ответ
> 1. **`Resource: "*"`** — даёт доступ ко всем resources of given type. Лучше: explicit bucket/table/topic ARNs.
> 2. **Long-lived AWS access keys в CI** — risk of leak. Лучше: GitHub OIDC + role assumption (см. L09-06).
> 3. **Один большой role на все workloads** — blast radius при compromise. Лучше: один role per workload (ingest, transform, observability).
> Дополнительно: combining audit + execute permissions; no MFA на human users; никогда не review IAM Access Analyzer findings.
