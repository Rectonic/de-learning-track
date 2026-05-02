# Runbook: <symptom-name>

**Trigger:** <alert text or условие>
**Owner team:** data-platform
**Last validated:** YYYY-MM-DD
**Severity:** P?

## Quick check (≤2 min)

Цель: подтвердить что это действительно тот случай, не false positive.

```sql
-- e.g.,
SELECT COUNT(*), COUNT(email) AS non_null
FROM warehouse.dim_customers
WHERE DATE(updated_at) = CURRENT_DATE;
```

**Если результат соответствует** (например, `COUNT(email) / COUNT(*) < 0.9`) → continue.
**Если нет** → false alarm, документируй и закрой alert.

## Mitigation (≤10 min)

Цель: снять симптом, разблокировать downstream. RCA — позже.

1. Step 1: <команда / SQL / PR>
   ```bash
   # пример
   ```
2. Step 2: ...
3. Notify: Slack #data-incidents с pre-written message.

## Investigation (≤30 min)

Цель: найти root cause или хотя бы достаточно для timeline.

1. Open Marquez/lineage backend.
2. Check upstream last successful run for dataset X.
3. SELECT schema-diff между runs (если есть schema-facet).
4. Check incoming source: was there schema change / volume change?

## Escalation criteria

Если за 30 мин не понимаешь причину **или** ухудшается → промоушен P? → P?-1, paging второго oncall + lead.

## Post-incident

1. Live `timeline.md` сохрани в `incidents/INC-<date>-<slug>/`.
2. В течение 48ч — заполнить postmortem template.
3. Action items в JIRA, deadline 2 weeks для quick-wins.

## See also

- [[L10-06-incident-simulation-postmortem]] — методика
- [[L10-05-freshness-volume-alerts]] — alert source
- [[L10-04-openlineage-marquez]] — lineage browse
