# Security Review — Retail 360 Data Platform

> One-pager для capstone defense.
> Last updated: 2026-04-28
> Auditor: <peer reviewer>

## Summary

Retail 360 platform handles PII (email, phone, address) под GDPR + SOC2 compliance. Architecture применяет defense-in-depth: VPC + IAM least-privilege + encryption + audit + lineage-based PII tracking. GDPR right-to-erasure SLO < 24h; legal cap 30 дней.

## Threat model (STRIDE summary)

Полный per-component table в `threat-model.md`. Top-5 critical threats:

1. **S/E — Compromise CI runner → AWS access**: GitHub OIDC + role assumption, не long-lived keys (см. ADR L09-06).
2. **I — S3 bucket public misconfiguration**: Block Public Access enforced at account-level + bucket-level + AWS Config rule.
3. **T — Tampering bronze raw data**: Versioning enabled + immutable lifecycle rule (deny DELETE на bronze).
4. **D — Athena query exhaustion budget**: `bytes_scanned_cutoff_per_query=1GB` + workgroup quotas.
5. **R — Lack of audit trail**: CloudTrail account-wide + 7-year S3 archive + Athena query history retained 90d.

## Data classification

См. `data-classification.md`. Counts:
- 1 Restricted (PII): customers (email, phone, address).
- 3 Confidential: orders (with customer link), payments, support tickets.
- 4 Internal: products, inventory, fulfillment, sales agents.
- 5 Public: aggregated dashboards, public catalogs, ML feature stats.

## Encryption strategy

| Layer | Choice | Rotation |
|---|---|---|
| S3 raw + silver | SSE-S3 default | n/a |
| S3 PII (customer table) | SSE-KMS dedicated CMK | yearly |
| Athena results | SSE-S3 workgroup-enforced | n/a |
| MSK at-rest | SSE-KMS | yearly |
| MSK in-transit | TLS 1.3 | n/a |
| RDS Postgres (Marquez DB) | RDS encryption + TLS | yearly |
| Snapshots | inherit base encryption | yearly |
| Secrets Manager | AWS-managed CMK | per secret rotation |

KMS key policies: separate audit role from execute role. Key usage logged via CloudTrail.

## IAM least privilege

- 7 service IAM roles: ingestion, batch-transform, stream-transform, dbt, observability, lineage-collector, gdpr-deletion (see `iam.tf` from L09-05).
- Each role: `Resource:` ARN-explicit (no `*`).
- Conditional `aws:SourceVpc` and `aws:SecureTransport=true` где applicable.
- Long-lived keys: 0 (GitHub OIDC для CI, EC2 instance roles для compute).
- Quarterly review through IAM Access Analyzer + manual.

## Network

- All compute в private subnets (no public IPs).
- VPC endpoints для S3, DynamoDB, KMS — без NAT для AWS-internal traffic.
- Single NAT для outbound к internet (Salesforce, Stripe APIs).
- MWAA в private subnet, accessible через VPC peering от corp network.
- Marquez ALB private, accessible через corporate VPN.

## Audit & detection

- **CloudTrail**: account-wide, 7-year S3 archive, KMS-encrypted log files.
- **GuardDuty**: enabled, $20-30/мес для our scale.
- **VPC Flow Logs**: enabled на critical subnets, 30 days retention.
- **OpenLineage**: column-level lineage для PII tracking + access path.
- **Athena query history**: retained 90 days в workgroup.

## GDPR compliance

См. `gdpr-runbook.md`. Highlights:
- Erasure SLO 24h, legal cap 30 дней.
- Backup retention 30 дней (sync с GDPR window).
- Lineage Marquez identifies все datasets с user_id.
- Iceberg DELETE для silver/gold (atomic, no full rewrite).
- Audit log в `audit.gdpr_deletions` с timestamp + IAM caller + ticket.
- Periodic dry-runs quarterly для validate flow.

## Gaps & Y2 roadmap

- **Centralized secrets с rotation**: Vault или Secrets Manager rotation Lambda.
- **Column-level encryption** для PII (текущий fix: KMS per-table).
- **Fine-grained access control**: Lake Formation для column-level.
- **Automated PII detection**: Macie scheduled на S3 buckets.
- **Bug bounty / penetration testing** quarterly.

## Compliance status

- ☑ GDPR: erasure flow, retention, audit log.
- ☑ SOC2 Type II prerequisites: audit logging, access reviews, change management через CI.
- ☐ ISO 27001: Y3 — not in scope for capstone.
- ☐ HIPAA: not applicable (no PHI).
- ☐ PCI-DSS: not applicable (Stripe handles PAN, мы видим только tokenized references).
