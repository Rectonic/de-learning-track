# Quiz — L01-09 Dedup patterns

> Confidence до: __ / 5

> [!question] 1. Назови 4 типа дублей
> [!success]- Ответ
> (1) Exact duplicate — идентичные строки. (2) Soft duplicate — один business key, разный loaded_at/source. (3) Late update — обновление той же строки пришло позже. (4) Conflicting — один business key, разные бизнес-значения (это уже не дубль, а конфликт).

> [!question] 2. Когда DISTINCT правильный ответ?
> [!success]- Ответ
> Только когда все колонки одинаковые (true exact duplicate). На практике — почти никогда, потому что реальные дубли отличаются хотя бы по timestamp/source_id, и DISTINCT их не схлопнет.

> [!question] 3. Канонический dedup pattern
> [!success]- Ответ
> ```
> WITH ranked AS (SELECT *, ROW_NUMBER() OVER (PARTITION BY business_key ORDER BY tiebreaker_chain) AS rn FROM raw)
> SELECT * FROM ranked WHERE rn = 1;
> ```

> [!question] 4. Что такое tiebreaker chain?
> [!success]- Ответ
> Несколько ORDER BY критериев, образующих data contract: что считается «свежим», что разрешает ничью. Например: updated_at DESC → loaded_at DESC → source_priority ASC. Без явного chain dedup не детерминистский.

> [!question] 5. В Postgres есть QUALIFY?
> [!success]- Ответ
> Нет. QUALIFY есть в DuckDB / Snowflake / BigQuery / Databricks SQL. В Postgres пиши через CTE с ROW_NUMBER и фильтр rn = 1 в outer SELECT.

> [!question] 6. Чем opasen ROW_NUMBER без явного ORDER BY?
> [!success]- Ответ
> Без ORDER BY (или с не-уникальным) выбор представителя не детерминистский — каждый прогон может выбрать другую строку. Это значит, что метрики поверх такого dedup могут «гулять» между прогонами без видимой причины.

> [!question] 7. Зачем dedup делать на bronze, а не в каждом запросе?
> [!success]- Ответ
> Один источник правды. Если каждый запрос пишет свой dedup, разные команды могут выбрать разные tiebreaker'ы и получить разные числа. Dedup на bronze (или silver) — единый contract. Запросы поверх — простые.

> [!question] 8. Что с conflicting dups?
> [!success]- Ответ
> Это не дубли, а несовместимые версии. Технического решения нет — нужно бизнес-решение: source priority, escalation, или quarantine. ROW_NUMBER молча выберет один — это маскировка проблемы. Conflicting должны попадать в DQ alerts.

> Confidence после: __ / 5
