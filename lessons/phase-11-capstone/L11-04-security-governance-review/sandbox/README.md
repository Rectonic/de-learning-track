# Sandbox — L11-04

## Goal

Заполнить 4 security artifacts: review one-pager, threat model, data classification, GDPR runbook. На capstone-defense эти documents становятся вашим main material для security вопросов.

## Files

- `security-review.md` — one-pager обзор для defense (5 минут чтения).
- `threat-model.md` — STRIDE per-component table.
- `data-classification.md` — datasets ↔ class ↔ encryption / access.
- `gdpr-runbook.md` — пошаговый процесс erasure.

## Walkthrough

### Step 1 — Read templates
Все 4 готовы как эталон Retail 360. Прочитай и адаптируй для своего capstone.

### Step 2 — Apply STRIDE to your components
Open `threat-model.md` и для каждого component твоего C4 L2:
- Применяй S/T/R/I/D/E последовательно.
- Каждой угрозе rating 🟢/🟡/🔴 + конкретный mitigation.
- Top-5 critical → highlighted.

### Step 3 — Classify data
Для каждого dataset из твоей матрицы:
- Public / Internal / Confidential / Restricted-PII.
- PII columns explicitly listed.
- Hash strategy + retention + masking strategy для lower envs.

### Step 4 — GDPR drill
Если есть AWS sandbox с Iceberg tables — actual run на test user:
```bash
python scripts/delete_user.py --user-id test-user-001 --ticket GDPR-DRILL --executor self
python scripts/verify_deletion.py --user-id test-user-001
```
Замерь end-to-end time. SLO 24h, target < 1h для simple case.

### Step 5 — Mock defense

Compliance officer challenges:
- "Покажи как удалишь usr-12345" → walk через Marquez + script.
- "Что с backup?" → 30-day retention sync, GDPR Art. 17(3)(e) compliance.
- "Если script упал mid-execution?" → audit log status `INITIATED` (not COMPLETED), retry capable.
- "Кто видит PII в dev environment?" → tokenized в lower envs (data classification policy).

CISO challenges:
- "Top-5 threats?" → STRIDE table top-5.
- "Что если CI runner compromised?" → OIDC + role assumption, no long-lived keys.
- "Public S3 bucket — defenses?" → BPA account+bucket level + Config rule.

## Acceptance

- [ ] Security review one-pager заполнен.
- [ ] STRIDE table для ≥8 components.
- [ ] Top-5 critical threats highlighted.
- [ ] Data classification: 4 уровня с примерами datasets каждого.
- [ ] PII column registry с hash strategy + retention.
- [ ] GDPR runbook с 5 шагами + audit table schema.
- [ ] Quarterly drill plan документирован.
- [ ] Defense readiness: за 5 минут можешь walk через любую section.
