# Sandbox — L10-01

Этот урок — **policy + classification practice**. Без кода.

## Steps

1. Скопируй `templates/quality-policy.md` в `docs/quality/quality-policy.md` твоего проекта.
2. Адаптируй tier'ы под свои реальные модели.
3. Заполни severity matrix реальными именами owners (даже если только ты).

## Practice — classify these

Расклассифицируй каждый incident в severity. Запиши решение и rationale.

1. `fct_orders` имеет 0 rows за сегодня; экзекутивный dashboard показывает $0 revenue в 9am exec meeting.
2. dbt test `not_null` падает на 0.001% rows в `dim_customers` (5 rows из 500k).
3. Source `orders.events` Kafka lag = 2 hours в 6pm пятница.
4. dbt warning: `accepted_values` для `country` пропустил 'XX' в одной row.
5. Iceberg compaction job упал, не успел перезапустить — data есть, но в 1000 small files (perf degradation).

> [!success]- Suggested classification
> 1. **P0** — exec dashboard, $impact видим, exec exposure.
> 2. **P2** — низкий процент, но Tier 1 → escalate до P1 если PK affected.
> 3. **P1** — Kafka lag 2h может перерасти в P0 если не fix к утру; same-day fix.
> 4. **P3** — warning, не error; backlog.
> 5. **P2** — не business-blocking, но perf деградация — current sprint.

## Acceptance

- [ ] `quality-policy.md` адаптирован под retail360.
- [ ] 5 incidents выше расклассифицированы и rationale записан.
- [ ] Понимаешь, в каких случаях Tier 1 → P0 vs P1.
- [ ] Знаешь свой escalation path (даже если ты единственный owner).
