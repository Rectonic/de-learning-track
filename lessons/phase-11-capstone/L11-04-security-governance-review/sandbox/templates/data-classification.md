# Data Classification — Retail 360

> Каждый dataset / column tagged по sensitivity. Drives encryption, access scope, retention, masking.

## Classes

| Class | Encryption | Access | Retention | Masking lower envs |
|---|---|---|---|---|
| **Public** | optional | broad read | ∞ | n/a |
| **Internal** | SSE-S3 default | role-based read | 7 лет | n/a |
| **Confidential** | SSE-KMS | tight ACL (per-role) | 7 лет (compliance) | hash with project-specific salt |
| **Restricted (PII)** | SSE-KMS dedicated CMK + column-level | minimum scope | rule-based (GDPR-aware) | tokenize / fake-data |

## Datasets matrix

### Bronze layer

| Dataset | Class | PII columns | Notes |
|---|---|---|---|
| bronze.users (Salesforce) | Restricted | email, phone, full_name, address, dob | Source of truth для customer profiles |
| bronze.orders (Postgres CDC) | Confidential | user_id (links to PII), shipping_address | shipping_address = PII через linkage |
| bronze.payments (Stripe events) | Confidential | user_id, last4, card_brand | last4 not full PAN (Stripe handles full) |
| bronze.support_tickets | Confidential | user_id, message_text (может содержать PII) | NLP scan для inline PII Y2 |
| bronze.clickstream | Internal | user_id (when logged-in), session_id | IP address Internal (не PII per se в EU) |
| bronze.products | Public | none | product catalog |
| bronze.partners_csv | Internal | none (anonymized партнёром) | varies per partner |

### Silver layer

| Dataset | Class | PII columns | Notes |
|---|---|---|---|
| silver.fct_orders | Confidential | user_id (FK), shipping_address | join-able с PII |
| silver.dim_customers | Restricted | email_hash, phone_hash, full_name | hashes used для ML; clear values только в gold с tight ACL |
| silver.fct_payments | Confidential | user_id, last4 | |
| silver.fct_clickstream | Internal | user_id_hash | hashing pre-silver |
| silver.dim_products | Public | none | |

### Gold layer (marts)

| Dataset | Class | PII columns | Notes |
|---|---|---|---|
| gold.mart_revenue_daily | Internal | none (aggregated) | $/day per category |
| gold.mart_customer_engagement | Confidential | user_id_hash, segment | для marketing activation |
| gold.mart_pii_directory | Restricted | email, phone, all clear PII | exclusively для GDPR ops + executive marketing с MFA |
| gold.fact_features_ml | Confidential | user_id, hashed columns only | data scientists access |
| gold.public_dashboard_metrics | Public | none | external-facing |

### Operational

| Dataset | Class | Notes |
|---|---|---|
| audit.cloudtrail | Restricted | (contains principal IDs, IAM actions — sensitive operationally) |
| audit.gdpr_deletions | Confidential | who/when/which user deleted |
| dbt_test_failures | Internal | failing rows могут включать PII если test на PII column |

## PII column registry

Quick reference для всех PII columns в платформе:

| Column | Datasets | Hash strategy | Backup / archive | GDPR delete-by |
|---|---|---|---|---|
| email | bronze.users, gold.mart_pii_directory | SHA-256 + per-org salt | yes | user_id |
| phone | bronze.users, gold.mart_pii_directory | SHA-256 + salt | yes | user_id |
| full_name | bronze.users, gold.mart_pii_directory | salted hash | yes | user_id |
| address | bronze.users, gold.mart_pii_directory | salted hash | yes | user_id |
| dob | bronze.users | tokenize (year-only retained для analytics) | yes | user_id |
| ip_address | bronze.clickstream | truncated /24 для IPv4 | 30 day retention | session_id (not user-link) |
| last4 (card) | bronze.payments | retained as-is (not full PAN per PCI) | yes | user_id |

## CI gate

PR adding new column в any model requires:
- `meta.contains_pii: true|false` в dbt yml.
- If true: classification class и hash strategy.
- If touches Restricted: requires dual review (DE + Security).

## Y2 improvements

- Macie automated scanning S3 для unknown PII.
- Lake Formation column-level access control.
- Tokenization service (vs hashing) для reversible mapping.
