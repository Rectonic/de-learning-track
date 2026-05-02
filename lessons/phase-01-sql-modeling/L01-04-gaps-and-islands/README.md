---
lesson_code: L01-04
phase: 1
order: 4
title: Gaps and Islands
duration_hours: 1.5
prerequisites: [L01-03]
project: P1
artifacts:
  - sql/session-gaps.sql — сессии пользователя с 30-min таймаутом
  - паттерн «гэп между событиями + group_id»
tags: [sql, gaps-and-islands, sessionization, window]
status: ready
last_reviewed: 2026-04-27
---

> [!info] Зачем этот урок
> «Объедини последовательные дни активности в streak'и», «найди сессии пользователя по 30-минутному таймауту», «найди пропуски в нумерации заказов» — это все задачи класса **gaps & islands**. Это самая красивая SQL-техника, которую обязан знать DE.

## Outcomes

После урока ты:
1. Распознаёшь задачу gaps&islands по описанию.
2. Применяешь паттерн **«разница рангов»** или **«lag + sum() OVER»** для group_id.
3. Реализуешь sessionization (заказы → сессии с таймаутом X минут).
4. Находишь пропуски в последовательностях (missing IDs, gaps в датах).
5. Применяешь это к задачам собеседования.

## Концепт

> [!abstract] Mental model
> Gaps&islands — это всегда **«найди границы и пометь группы»**. Граница = условие «новая группа», группа = последовательность подряд. Решение строится на **сумма флагов начала группы поверх ORDER BY → group_id**.

### Канонический паттерн (sessionization)

```sql
WITH events AS (
    SELECT customer_id, order_ts FROM orders
),
flagged AS (
    SELECT
        customer_id,
        order_ts,
        CASE WHEN order_ts - lag(order_ts) OVER w > INTERVAL '30 min'
                  OR lag(order_ts) OVER w IS NULL
             THEN 1 ELSE 0 END AS is_session_start
    FROM events
    WINDOW w AS (PARTITION BY customer_id ORDER BY order_ts)
),
sessioned AS (
    SELECT
        customer_id,
        order_ts,
        sum(is_session_start) OVER (PARTITION BY customer_id ORDER BY order_ts) AS session_id
    FROM flagged
)
SELECT
    customer_id,
    session_id,
    min(order_ts) AS session_start,
    max(order_ts) AS session_end,
    count(*) AS events_in_session
FROM sessioned
GROUP BY customer_id, session_id;
```

3 шага:
1. **Flag начала** — `lag` + условие («гэп больше X» или «ранг != предыдущий+1»).
2. **Cumulative sum флагов** = group_id.
3. **GROUP BY group_id** для агрегации.

### Альтернатива: «row_number() − rank()»

Для последовательностей чисел/дат:

```sql
SELECT
    customer_id,
    activity_date,
    activity_date - (row_number() OVER (PARTITION BY customer_id ORDER BY activity_date) || ' days')::interval AS group_anchor
FROM daily_activity;
```

Если `group_anchor` одинаковый — строки в одной island.

### Найти missing IDs

```sql
SELECT order_id + 1 AS missing_from
FROM orders
WHERE NOT EXISTS (SELECT 1 FROM orders o2 WHERE o2.order_id = orders.order_id + 1)
  AND order_id < (SELECT max(order_id) FROM orders);
```

Или через `generate_series` + LEFT JOIN.

## Шаги

1. Прогон `templates/01-sessions.sql`.
2. Реши `exercises/01-streaks.md` (consecutive-days streak per customer).
3. Реши `exercises/02-missing-ids.md`.

## Interactive scenario

> [!warning] Сценарий
> Продакт спросил: «средняя длина сессии пользователя на сайте, сессия = заказы в пределах 30 минут друг от друга». Аналитик принёс цифру 2.4 события/сессия. Ты не уверен, как считать. Что проверишь?

> [!success]- Разбор
> 1) Какая граница сессии (включает 30 минут или строго больше)? 2) Что считать первым событием в сессии (первый заказ или session-open?) 3) Учитываются ли отменённые заказы? 4) Сессия per customer или включая разные устройства? Без ответов — цифра не имеет смысла. Это «требования» — половина работы DE.

## AI prompts

> [!example] Recognise the pattern
> «У меня задача: [описание]. Это gaps & islands? Если да — какой подход (lag-flag-sum vs rownum-diff)? Дай псевдокод.»

## Quiz

См. [[quiz|quiz.md]].

## Anki

См. [[anki|anki.csv]].

## External repos

См. [[external-repos|external-repos.md]].

## Project artifact

```
sql/session-gaps.sql
sql/customer-streaks.sql
```

## Exit criteria

- [ ] Sessionization пишешь без подсматривания за 5 минут.
- [ ] Знаешь оба паттерна (lag-sum и rownum-diff).
- [ ] Можешь объяснить, почему `sum() OVER (ORDER BY ...)` создаёт group_id.

## Spaced repetition

- **D1:** напиши «consecutive days streak» для customer_id.
- **D7:** реши Leetcode-задачу про consecutive numbers через gaps&islands.
- **D30:** объясни паттерн на собеседовании за 60 секунд.
