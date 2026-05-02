---
lesson_code: L01-10
phase: 1
order: 10
title: SQL mystery — почему revenue не сходится
duration_hours: 2
prerequisites: [L01-05, L01-09]
project: P1
artifacts: [revenue-mismatch.md, drill-down-checklist.md]
tags: [sql, debugging, root-cause, retail-360, finance]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> «Почему net revenue в дашборде не совпадает с финансовой выгрузкой?» — этот вопрос ты услышишь на каждой DE-роли. Он не про SQL — он про методологию: как двигаться от симптома к корневой причине через слои pipeline. Этот урок упаковывает 6 типичных причин расхождения в один interactive mystery.

## Outcomes

После урока ты можешь:
1. Применять чек-лист из 6 причин расхождения метрик: dedup, timezone, late-arriving facts, SCD2 history bug, status semantics, currency conversion.
2. Двигаться **снизу вверх** по medallion (raw → bronze → silver → gold), а не «гадать сверху».
3. Изолировать проблему через diff-запрос: левая сторона = твой расчёт, правая = эталон, GROUP BY ключу.
4. Документировать root cause в incident report формате, не «починил SQL и закрыл тикет».
5. Использовать data contract как пред-условие fix'а (нельзя чинить, не определив corrected truth).

## Prerequisites

- [[L01-05-kimball-grain-facts-dims]] — без понимания grain нельзя сравнивать метрики.
- [[L01-09-dedup-patterns]] — самая частая причина расхождения.

## Концепт

> [!abstract] Mental model
> Расхождение метрик — это **симптом**, у которого есть слой-источник. Двигайся снизу вверх:
> 1. Совпадает ли raw count с источником? (если нет — ingestion bug)
> 2. Совпадает ли bronze после dedup? (если нет — dedup rule неправилен)
> 3. Совпадает ли silver после joins/SCD2? (если нет — мерж dim неправильно подхватывает версии)
> 4. Совпадает ли gold? (если нет — agg неправильный, или filter лишний)
> 5. Совпадает ли в дашборде? (если нет — BI tool сам что-то считает)
>
> Ровно один из этих 5 уровней даст «не сходится». Это и есть твой root cause.

### 6 типичных причин расхождения revenue

| # | Причина | Симптом |
|---|---|---|
| 1 | **Dedup mismatch** | Один pipeline берёт latest, другой — first; разные tiebreaker'ы. |
| 2 | **Timezone offset** | Заказ 23:30 UTC попал в «вчера» в одном отчёте и в «сегодня» в другом. |
| 3 | **Late-arriving fact** | Заказ закрыт в субботу, попал в pipeline в понедельник; финансы видят его в субботе, BI — в понедельник. |
| 4 | **SCD2 history bug** | dim_customer без правильного `valid_from/valid_to` join'а — fact с заказа, сделанного вчера, подхватывает customer.country «текущий» вместо исторического. |
| 5 | **Status semantics drift** | Финансы считают `status IN ('completed', 'shipped')`, BI — только `'completed'`. |
| 6 | **Currency conversion** | Один считает в USD по daily fx-rate, другой — по monthly average. На периоде volatility расхождение 5–15%. |

### Правило detective работы

> [!tip] Diff-first, hypothesis-second
> Не пытайся сразу понять «почему». Сначала **изолируй**: где именно расходится? По какому order_id? По какому дню? По какой стране? Diff-запрос находит точные строки расхождения. После этого hypothesis-pool сильно сужается.

## Mystery (interactive)

> [!warning] Сценарий
> Финансы прислали отчёт: net revenue за март 2026 = $4.213M. Твой dashboard показывает $4.198M. Разница $15k. CFO просит ответ к завтра.
>
> Что делаешь — по шагам?

> [!success]- Решение
> **Шаг 1: Diff-запрос.** Не «почему», а «где?». Сравни по дням:
> ```sql
> SELECT date_trunc('day', order_ts)::date AS day,
>        SUM(amount_cents) FILTER (WHERE status='completed')/100.0 AS bi_revenue
> FROM gold.fct_orders_daily WHERE date_trunc('month', order_ts) = '2026-03-01'
> GROUP BY 1 ORDER BY 1;
> ```
> Сравни с финансовой выгрузкой. Найди день, где расхождение максимальное. Допустим — 2026-03-15: BI = $145k, finance = $158k.
>
> **Шаг 2: Сужай.** На том дне — diff по странам, статусам, source_id. Видишь, что расхождение в `country = 'US'` и `status = 'shipped'`.
>
> **Шаг 3: Hypothesis pool.** Status semantics — финансы считают `shipped` как revenue, ты — нет.
>
> **Шаг 4: Подтверди.** Запрос: добавь `status='shipped'` к фильтру → совпадает с финансами? Если да — root cause найден.
>
> **Шаг 5: Не чини сразу.** Запиши incident report. **Поговори с финансами и data product owner**: какой статус — правильный contract? Это бизнес-решение, не SQL-фикс. Может, `shipped` — это правильно (доход признан при отгрузке), и BI неправ. А может, наоборот.
>
> **Шаг 6: Зафиксируй contract.** В `docs/data-contracts/metrics/net_revenue.md`: «`net_revenue` includes `status IN ('completed', 'shipped')` as of 2026-03-15. Source of truth: finance team». Обнови metric_catalog.md ([[L01-05-kimball-grain-facts-dims#metric_catalog]]).
>
> **Шаг 7: Fix code + add test.** dbt singular test: `assert sum(amount where shipped) > 0 in any month` — иначе регрессия снова сломает контракт через 6 месяцев.

## Шаги (упражнение)

1. **Подними sandbox** (`make up && make seed-mystery`) — там специально внедрены все 6 причин на маленьком датасете.
2. **`templates/01-diff-query.sql`** — diff-шаблон, адаптируй под свой случай.
3. **`templates/02-six-suspects.sql`** — 6 запросов, каждый проверяет одну гипотезу.
4. **`exercises/01-revenue-mismatch.md`** — заполни как incident report.

## AI prompts

> [!example] Socratic check
> «Финансы говорят revenue = $4.213M, dashboard = $4.198M. Я сразу хочу проверить timezone. Не давай ответ — задай 3 вопроса, чтобы я не зациклился на одной гипотезе и пошёл по чек-листу из 6 причин».

> [!example] Senior review
> «Я нашёл расхождение и пофиксил SQL — добавил `status = 'shipped'` к net_revenue. Дай review: что я мог пропустить? Какие side effects на остальные метрики (avg_order_value, return_rate)? Где должен быть test? Кого надо нотифицировать?».

## Quiz

→ [[quiz]]

## Anki

→ `anki.csv`. Deck: `DE::Phase01::SQL`.

## External repos

→ [[external-repos]]

## Project artifact

`retail-360-data-platform/docs/incidents/2026-03-15-revenue-mismatch.md` — твой первый incident report. Шаблон в `exercises/01-revenue-mismatch.md`.

## Exit criteria

- [ ] Знаю 6 типичных причин расхождения метрик.
- [ ] Могу написать diff-запрос за 2 минуты.
- [ ] Понимаю «нельзя чинить, не определив corrected truth» — это бизнес-решение.
- [ ] Записал incident report в шаблонном формате.

## Spaced repetition

- D1: повтор 6 причин.
- D7: возьми любую расхождение из работы (или придуманную) — пройди по чек-листу.
- D30: вернись к incident report — всё ли в нём ясно для нового человека?
