# Quiz — L01-06 SCD type 2

> Confidence до: __ После: __

> [!question] 1. Что такое SCD2?
> [!success]- Ответ
> Versioned dimension: каждая запись = версия атрибутов на интервал [valid_from, valid_to). Сохраняет историю изменений.

> [!question] 2. 3 invariant-теста SCD2-таблицы?
> [!success]- Ответ
> 1) Нет двух current на один natural key. 2) Если customer существует — ровно одна current. 3) История непрерывна: `valid_to(prev) = valid_from(next)`.

> [!question] 3. Какие атрибуты SCD2, какие SCD1 для dim_customer?
> [!success]- Ответ
> SCD2: country, name (если важно для compliance/persona), сегмент. SCD1: email, phone (оперативные каналы), last_login_ts (не имеет аналитической истории). Это бизнес-решение в ADR.

> [!question] 4. Apply changes — 4 случая?
> [!success]- Ответ
> 1) Нет current — INSERT новой. 2) Current есть, атрибуты не изменились — ничего. 3) Изменились — UPDATE current (valid_to=now, is_current=false) + INSERT новой. 4) Все в одной транзакции.

> [!question] 5. JOIN fct с dim — что обязательно учитывать?
> [!success]- Ответ
> Привязку к версии на момент события: `WHERE order_ts BETWEEN valid_from AND COALESCE(valid_to, '2099-12-31')` или JOIN по surrogate key, проставленному в момент загрузки fct.

> [!question] 6. Что произойдёт без `is_current` фильтра в простом lookup?
> [!success]- Ответ
> Дубликаты строк (если у customer есть 2+ версии). Самая частая SCD-ошибка джунов.

> [!question] 7. Зачем surrogate key, если есть customer_id?
> [!success]- Ответ
> Customer_id одинаковый у всех версий. Surrogate уникален per версия. Fact ссылается на surrogate → знает, на какую версию dim'а смотрел в момент события.

> [!question] 8. Что делает dbt snapshot strategy='check'?
> [!success]- Ответ
> Сравнивает `check_cols` с предыдущим состоянием: если различия — закрывает старую версию (`dbt_valid_to`), открывает новую. То же, что ты сделал руками — но декларативно.

> [!question] 9. Можно ли SCD2 в один SELECT (idempotent reload)?
> [!success]- Ответ
> Да, через MERGE (Postgres 15+) или CTE с FULL OUTER JOIN. Идемпотентность: повторный запуск не дублирует. dbt snapshot — пример именно такой реализации.

> [!question] 10. Что хуже — потерять историю или дублировать fact?
> [!success]- Ответ
> Дублировать fact — обычно хуже: метрики становятся неверными, и это может остаться незамеченным. Потеря истории — заметна сразу. Поэтому стандарт — SCD2 + жёсткие invariant-тесты в CI.
