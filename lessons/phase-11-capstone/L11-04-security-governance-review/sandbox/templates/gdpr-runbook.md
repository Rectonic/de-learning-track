# GDPR Right-to-Erasure — Runbook

**Owner:** Data Platform Team
**SLO:** Erasure complete < 24h after request
**Legal cap:** 30 calendar days (GDPR Art. 17)
**Last validated:** 2026-04-28 (quarterly drill)

## Trigger

Request via:
1. **Web form** → Salesforce case → Compliance officer.
2. **Email** to `privacy@example.com` → Compliance officer.
3. **API** `POST /api/v1/gdpr/erasure` (auth required).

Compliance officer creates ticket `GDPR-YYYY-NNNN` in JIRA, assigns to DE on-call.

## Step 1 — Identify (≤30 min)

```bash
# 1.1 Identify user_id from email/phone
psql -c "SELECT user_id FROM gold.mart_pii_directory WHERE email = 'user@example.com';"

# 1.2 Find all datasets touching this user
# Query Marquez API for column-level lineage on user_id
curl -s "http://marquez/api/v1/lineage?nodeId=column:silver.fct_orders.user_id" \
  | jq '.graph.nodes[] | select(.type == "DATASET") | .id'
```

Expected result: 7 datasets (bronze.users, bronze.orders, bronze.payments, bronze.clickstream, silver.dim_customers, silver.fct_orders, gold.mart_pii_directory).

## Step 2 — Execute deletion (≤2h)

Run automated script:

```bash
python scripts/delete_user.py \
  --user-id usr-12345 \
  --ticket GDPR-2026-00041 \
  --executor "$(whoami)"
```

Script does:
1. Iceberg DELETE на silver/gold tables:
   ```sql
   DELETE FROM silver.dim_customers WHERE user_id = 'usr-12345';
   DELETE FROM silver.fct_orders   WHERE user_id = 'usr-12345';
   DELETE FROM gold.mart_pii_directory WHERE user_id = 'usr-12345';
   -- ...
   ```
2. Bronze immutable layer: запись в `gdpr_pending_deletes` table; cron job в 30 дней проводит fizical purge при rotation.
3. Запись audit log:
   ```sql
   INSERT INTO audit.gdpr_deletions (ticket, user_id, executor, datasets, started_at, completed_at)
   VALUES ('GDPR-2026-00041', 'usr-12345', 'bois', '[7 datasets]', '2026-04-28T10:00Z', '2026-04-28T10:08Z');
   ```

## Step 3 — Verify (≤30 min)

```bash
python scripts/verify_deletion.py --user-id usr-12345 --ticket GDPR-2026-00041
```

Verification:
- Iceberg DELETE: re-query `SELECT COUNT(*) WHERE user_id = ?` → 0 на всех silver/gold.
- Bronze: row marked в `gdpr_pending_deletes`, scheduled.
- Lineage: queries (по datasets containing user_id) → no results.

## Step 4 — Backup window

Backup retention 30 дней. После 30 дней:
1. Cron job в S3 lifecycle deletes backup partitions older than retention.
2. Glacier Deep Archive (compliance retention 7 years) использует "differential delete" — userdata zip-блоки с deleted user excluded из новых snapshots, старые сохраняются immutable per legal requirement.

Note: GDPR Art. 17(3)(e) допускает retention для legal compliance — это документировано в privacy notice.

## Step 5 — Document & respond (≤24h)

```bash
python scripts/gdpr_close_ticket.py \
  --ticket GDPR-2026-00041 \
  --notify-user
```

Tasks:
1. Update ticket в JIRA с completion timestamp + audit log link.
2. Generate erasure certificate (PDF) с 4 signatures: ticket-id, user-id, datasets, timestamp.
3. Email confirmation user (template `templates/erasure-confirmation.html`).
4. Compliance officer reviews и closes ticket.

## Failure modes

| Failure | Detection | Mitigation |
|---|---|---|
| User_id not found | Step 1 SELECT returns 0 rows | Manual lookup by email + ticket | 
| Iceberg DELETE fails partial | Step 3 verify finds residual | Retry с table rollback to pre-delete snapshot, restart |
| Bronze fizical purge cron fails | Monthly check fails | Manual S3 sync с filter |
| Audit log write fails | Script transaction abort | Re-run before exit script |
| Lineage misses dataset | Step 3 verify on adhoc dataset finds rows | Manual addition to scripts/datasets-with-user-id.yml + delete |

## Quarterly drill

Каждый Q (in production):
1. Pick test user (synthetic).
2. Generate test request (ticket GDPR-DRILL-NNNN).
3. Execute full flow.
4. Time end-to-end.
5. Document deviations + improvements.

Drill: 2026-04-28 — completed 8 minutes (script execution), 12 minutes total (incl. ticket / verify). SLO 24h ✅.

## Communication template

Email to user:
```
Subject: Your GDPR erasure request — completed

Dear <Name>,

Per your request <ticket-id>, we have erased your personal data from our systems on <date>.

Datasets affected: 7 (orders, customer profile, payments history, clickstream, dashboards, лineage marketing).

Some data may be retained for legal compliance (financial records — Tax law 7 лет, fraud detection — 5 years aggregate). These records are pseudonymized and не link к your identity.

Your erasure certificate is attached.

For questions: privacy@example.com

— Data Platform Team
```

## Audit table schema

```sql
CREATE TABLE audit.gdpr_deletions (
    deletion_id     UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    ticket          TEXT NOT NULL,
    user_id         TEXT NOT NULL,
    executor_role   TEXT NOT NULL,
    executor_user   TEXT NOT NULL,
    datasets        JSONB NOT NULL,       -- [{name, rows_deleted}]
    started_at      TIMESTAMPTZ NOT NULL,
    completed_at    TIMESTAMPTZ NOT NULL,
    bronze_purge_at TIMESTAMPTZ,           -- NULL until physical purge
    backup_purge_at TIMESTAMPTZ,           -- NULL until backup expiration
    status          TEXT NOT NULL,         -- INITIATED | COMPLETED | VERIFIED | CLOSED
    notes           TEXT
);
```
