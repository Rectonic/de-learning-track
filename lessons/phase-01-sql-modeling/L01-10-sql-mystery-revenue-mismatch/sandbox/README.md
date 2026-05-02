# Sandbox — L01-10 SQL mystery

База: `phase-00-foundation/L00-03/sandbox`.

## Файлы

- `templates/01-diff-query.sql` — diff-шаблон (BI vs финансы) по дню/стране/статусу.
- `templates/02-six-suspects.sql` — 6 запросов, каждый проверяет одну гипотезу из чек-листа.
- `exercises/01-revenue-mismatch.md` — incident report шаблон.

## Запуск

```bash
make up && make seed-mystery
make psql
```

`seed-mystery` создаёт мини-датасет с искусственно внедрёнными bug'ами:
- `gold.fct_orders_daily` (BI side) с status='completed' only.
- `finance_export.csv` с status IN ('completed', 'shipped') и другими fx.
- timezone разница на одной строке.
- SCD2 customer.country menyaetsya на одного клиента в середине марта.

Цель: пройди по `02-six-suspects.sql` и найди **которые** из 6 причин реально присутствуют в этом датасете.
