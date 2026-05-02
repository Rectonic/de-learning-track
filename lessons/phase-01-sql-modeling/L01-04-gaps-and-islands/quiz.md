# Quiz — L01-04 Gaps and Islands

> Confidence до: __ После: __

> [!question] 1. Что такое gaps & islands задача?
> [!success]- Ответ
> Класс задач, где надо сгруппировать **последовательные** строки по условию (без пропусков). Islands = последовательности, gaps = пропуски между ними.

> [!question] 2. Каноничный 3-шаговый паттерн?
> [!success]- Ответ
> 1) lag + флаг начала группы. 2) `sum(flag) OVER (ORDER BY)` = group_id. 3) GROUP BY group_id для агрегации.

> [!question] 3. Почему `sum()` поверх флагов даёт group_id?
> [!success]- Ответ
> Каждый раз, когда флаг = 1, кумулятивная сумма увеличивается. Все строки до следующего флага получают то же число. Это и есть «id острова».

> [!question] 4. Сессионизация заказов с таймаутом 30 мин — флаг?
> [!success]- Ответ
> `CASE WHEN order_ts - lag(order_ts) OVER w > INTERVAL '30 min' OR lag IS NULL THEN 1 ELSE 0 END`. Первая строка в partition — обязательно начало.

> [!question] 5. Почему `OR lag IS NULL` важно?
> [!success]- Ответ
> Без него первая строка customer'а получит `is_start = 0`, и cumulative sum для неё будет 0 (а должно быть 1). Все её сессии сместятся.

> [!question] 6. Альтернативный паттерн «row_number() - row_number() ORDER BY date»?
> [!success]- Ответ
> Для последовательных дат: разница `date - row_number()::int days` одинаковая для строк в одной island. Group anchor = эта разница. Работает только когда последовательность по 1.

> [!question] 7. Как найти missing IDs (1, 2, 4, 5 — не хватает 3)?
> [!success]- Ответ
> `WHERE order_id + 1 NOT IN (SELECT order_id FROM ...)` или `generate_series(min, max) LEFT JOIN orders ON id WHERE orders.id IS NULL`. Второй вариант масштабируется лучше.

> [!question] 8. Можно ли gaps & islands решить без window?
> [!success]- Ответ
> Можно через self-join + cursor, но это медленно и неподдерживаемо. Window-паттерн — стандарт индустрии.

> [!question] 9. PARTITION BY в sessionization — что выбираем?
> [!success]- Ответ
> Сущность, внутри которой считаем сессии: `customer_id` (если сессия per customer) или `(customer_id, device_id)` (если разные устройства = разные сессии).

> [!question] 10. Что важно уточнить у продакта про сессию?
> [!success]- Ответ
> 1) Граница включающая или строго больше? 2) Что событие открытия сессии? 3) Какие events засчитываем (page-view, click, purchase)? 4) Per user или per device? Без ответов — метрика не имеет смысла.
