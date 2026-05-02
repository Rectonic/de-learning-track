# Incident report — Revenue mismatch (шаблон)

> Сохраняй в `retail-360-data-platform/docs/incidents/YYYY-MM-DD-revenue-mismatch.md`.

## Symptom

- **Дата обнаружения:** 2026-03-16 09:14 UTC.
- **Описание:** Финансовый отчёт за март 2026 показывает net revenue = $4.213M, BI dashboard `revenue_overview` за тот же период = $4.198M. Δ = +$15.0k (0.36%).
- **Severity:** P2 — расхождение < 1%, но Q1 close через 5 дней.

## Detection

- **Кто заметил:** CFO Alice Johnson через email finance@retail360.io.
- **Канал:** #data-help в Slack, тикет DATA-1492.
- **Trigger:** ручная сверка перед публикацией Q1 report.

## Diff result

После diff-запроса (`templates/01-diff-query.sql`):

| День | BI sum | Finance sum | Δ |
|---|---|---|---|
| 2026-03-15 | $145,200 | $158,840 | +$13,640 |
| 2026-03-22 | — | — | +$1,360 |
| остальные дни | matched | matched | 0 |

На 2026-03-15: расхождение по country=US, status=shipped.

## Root cause

**Status semantics drift.** Финансовый pipeline признаёт revenue при `status IN ('completed', 'shipped')`. BI pipeline (модель dbt `gold.fct_orders_daily`) — только при `status = 'completed'`. Договорённость по shipped не была зафиксирована — статус добавлен в источник 2026-02-28 без обновления metric catalog.

Suspect chain check (`templates/02-six-suspects.sql`):
- Suspect 1 (dedup): clean. ✅
- Suspect 2 (timezone): clean. ✅
- Suspect 3 (late-arriving): 2 заказа на $1,360 — minor, отдельный action item.
- Suspect 4 (SCD2): clean. ✅
- Suspect 5 (status semantics): **MATCH** — `shipped` revenue в марте = $13,640. ✅
- Suspect 6 (currency): clean. ✅

## Decision (corrected truth)

- Поговорил с CFO + Product Owner Bob Lee.
- **Решение:** revenue признаётся при отгрузке (status `shipped` и `completed`). Это соответствует accounting principle (revenue recognition at fulfillment).
- **Authority:** Finance team (Alice Johnson).
- **Effective date:** ретроспективно с 2026-02-28 (когда status `shipped` добавлен в source).

## Fix

1. Обновлён `metric_catalog.md`:
   ```
   net_revenue: SUM(amount_cents) FILTER (WHERE status IN ('completed', 'shipped')) / 100.0
   ```
2. dbt модель `gold.fct_orders_daily` обновлена.
3. `dbt run --select gold.fct_orders_daily+` для перерасчёта затронутых нижестоящих моделей.

## Test added

`tests/dbt/singular/test_net_revenue_includes_shipped.sql`:
```sql
-- Failing test: если в любом месяце revenue по shipped > 0, но не учтён в net_revenue.
SELECT date_trunc('month', day) AS mo,
       SUM(revenue_cents) FILTER (WHERE status = 'shipped') AS shipped_revenue
FROM {{ ref('fct_orders_daily') }}
GROUP BY 1
HAVING SUM(revenue_cents) FILTER (WHERE status = 'shipped') > 0
   AND NOT EXISTS (...)  -- проверка, что net_revenue их учитывает
```

## Action items / prevention

- [x] Обновить metric catalog.
- [x] Обновить dbt модель + добавить test.
- [ ] **Process:** при добавлении нового статуса в source — обязательная задача обновить metric catalog (added в `06_WEEKLY_OPERATING_SYSTEM.md` weekly review).
- [ ] **Investigate Suspect 3** (late-arriving facts $1,360) — отдельный тикет DATA-1493.
- [ ] **Comm:** Slack-message в #data-announce с change log изменения net_revenue.

## Lessons learned

- Diff-first methodology сработала: 2 минуты на diff → root cause sub-hour. Без diff'а зашёл бы по гипотезам и потерял полдня.
- Single source of truth (metric catalog) — обязательная инфраструктура. Без него каждое расхождение — повторяющаяся история.
- Status changes в source — это data contract change. Должно быть обязательное Slack-уведомление от source team.
