# Threat Model — Retail 360

> STRIDE applied per-component. Each row: S/T/R/I/D/E threats + mitigation.

## Notation

- **S**=Spoofing identity, **T**=Tampering data, **R**=Repudiation, **I**=Info disclosure, **D**=DoS, **E**=Elevation of privilege.
- Rating: 🔴 critical / 🟡 medium / 🟢 mitigated.

## Components matrix

### S3 buckets (raw, silver, gold)

| Threat | Risk | Mitigation |
|---|---|---|
| S — Stolen IAM key gets bucket access | 🟢 | OIDC + role assumption, no long-lived keys (L09-06) |
| T — Adversary modifies bronze data | 🟡 | Versioning + lifecycle rule preventing DELETE on bronze prefix |
| R — Cannot prove who modified | 🟢 | CloudTrail S3 data events on critical buckets |
| I — Public bucket leak | 🔴→🟢 | Block Public Access account+bucket level + AWS Config rule |
| D — Bucket access throttled | 🟡 | Use prefix-based partitioning (avoid hot prefix) |
| E — Service role escalation | 🟢 | Per-job role least privilege (L09-05) |

### Athena

| Threat | Risk | Mitigation |
|---|---|---|
| S — Unauthorized analyst query | 🟢 | IAM + workgroup-level access control |
| T — Query results tampered | 🟢 | SSE-S3 result encryption, immutable result bucket |
| R — Cannot prove who queried PII | 🟢 | Athena query history (90d) + CloudTrail |
| I — Cross-tenant query leak | 🟢 | Workgroup-level isolation |
| D — Runaway query exhausts budget | 🔴→🟢 | bytes_scanned_cutoff_per_query=1GB + concurrency 25 |
| E — Service role escalation | 🟢 | Athena execution role separate from data access role |

### MWAA Airflow

| Threat | Risk | Mitigation |
|---|---|---|
| S — Adversary triggers DAG | 🟡 | MWAA web UI behind VPC + IAM + corp VPN |
| T — DAG code modified | 🟢 | DAGs in Git + CI gating + S3 sync immutable |
| R — Cannot prove who triggered | 🟢 | MWAA audit logs to CloudWatch |
| I — Connection secrets leak | 🟢 | Secrets Manager (L09-06), no plaintext в DAG code |
| D — Worker exhaustion | 🟡 | MWAA Small autoscale configured |
| E — Task escalation via XCom | 🟡 | XCom not used для secrets; idempotent_task pattern (L06-04) |

### MSK (Kafka)

| Threat | Risk | Mitigation |
|---|---|---|
| S — Producer impersonation | 🟢 | IAM auth + ACLs |
| T — Message tampering in-flight | 🟢 | TLS 1.3 in-transit |
| R — Cannot prove producer | 🟡 | Broker logs + auth logs to CloudWatch |
| I — Topic leak via misconfigured ACL | 🟡 | ACL review quarterly |
| D — Producer flood | 🟡 | MSK quotas per IAM principal |
| E — Consumer escalation | 🟢 | Read-only ACL для analytics consumers |

### EMR Serverless

| Threat | Risk | Mitigation |
|---|---|---|
| S — Job submitted by external | 🟢 | IAM only (Airflow/CI roles) |
| T — Job code tampered | 🟢 | Code in S3 + IAM read-only execution |
| R — Cannot trace job actor | 🟢 | EMR app logs + CloudTrail |
| I — Job logs leak data | 🟡 | Logs to dedicated bucket с restricted ACL, no PII в logs (validated в CI) |
| D — Cost explosion | 🔴→🟢 | EMR Serverless max workers + budgets (L11-03) |
| E — Cluster role abuse | 🟢 | EMR app exec role least-priv |

### Marquez (lineage backend)

| Threat | Risk | Mitigation |
|---|---|---|
| S — Spoofed event emit | 🟡 | Marquez API behind ALB + auth header (TODO Y2) |
| T — Lineage tampering | 🟡 | DB-only writes via API (no direct DB access) |
| R — Cannot trace emitter | 🟢 | Producer field в OpenLineage event |
| I — Marquez UI exposes PII | 🟡 | UI behind VPN; no PII в schema-facets (validated) |
| D — Volume spike | 🟢 | RDS-backed, scales to typical load |
| E — RDS escalation | 🟢 | RDS in private subnet, no public endpoint |

### Secrets Manager

| Threat | Risk | Mitigation |
|---|---|---|
| S — Stolen IAM credentials access secrets | 🟢 | OIDC + short-lived sessions + condition keys |
| T — Secret value modified | 🟢 | Audit log в CloudTrail |
| R — Cannot prove who fetched | 🟢 | Detailed CloudTrail data events |
| I — Plain text logging by app | 🟡 | App-level secret-redaction in logs (CI lint) |
| D — Throttling on secret fetch | 🟢 | App-level cache (15-min TTL) |
| E — Cross-secret access | 🟢 | Per-secret resource policy |

### CI/CD (GitHub Actions)

| Threat | Risk | Mitigation |
|---|---|---|
| S — Forked PR runs CI с access | 🟢 | OIDC trust policy `sub` filter to main branch |
| T — Workflow tampered | 🟢 | CODEOWNERS на `.github/workflows/` |
| R — Cannot trace deploy | 🟢 | GitHub audit log + AWS CloudTrail (deploy role logs) |
| I — Secrets in logs | 🟢 | `add-mask` directive, secret-scanning |
| D — Workflow loop | 🟡 | Workflow concurrency-limit |
| E — Privilege escalation via reusable workflow | 🟡 | Pin reusable workflows к specific SHA |

## Top-5 critical threats

1. 🔴 **I — Public S3 bucket leak** → BPA + Config rule.
2. 🔴 **D — Athena cost explosion** → bytes_scanned_cutoff.
3. 🟡 **S — Marquez API spoofing** → API auth Y2.
4. 🟡 **I — EMR job logs leak data** → CI lint + dedicated log bucket.
5. 🟡 **R — MSK producer audit gaps** → broker log retention review.

## Review cadence

- Quarterly: re-run STRIDE on any new component.
- After each new ADR: identify new attack surface.
- After each incident: update threat model with new findings.
