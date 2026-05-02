# Quiz — L01-10 SQL mystery

> Confidence до: __ / 5

> [!question] 1. С чего начинать расследование расхождения метрик?
> [!success]- Ответ
> С diff-запроса (где именно расходится — день, страна, статус), а НЕ с гипотез о причине. Diff сужает hypothesis pool. Потом — гипотезы по 6 причинам.

> [!question] 2. Назови 6 типичных причин расхождения revenue
> [!success]- Ответ
> (1) Dedup mismatch; (2) Timezone offset; (3) Late-arriving fact; (4) SCD2 history bug; (5) Status semantics drift; (6) Currency conversion (daily vs monthly fx).

> [!question] 3. В каком порядке двигаться по medallion при расследовании?
> [!success]- Ответ
> Снизу вверх: raw → bronze → silver → gold → BI dashboard. На каждом уровне — совпадает ли count/sum с предыдущим. Ровно один уровень даст расхождение — это root cause.

> [!question] 4. Почему «починить SQL и закрыть тикет» — антипаттерн?
> [!success]- Ответ
> Расхождение метрик — обычно симптом отсутствующего contract'а. Если просто переписать SQL под одну сторону, через 3 месяца контракт снова будет нарушен. Нужно: (1) выяснить корректную истину с бизнесом, (2) зафиксировать в metric catalog, (3) добавить тест против регрессии.

> [!question] 5. SCD2 history bug — как симптом?
> [!success]- Ответ
> Fact pulls «текущий» customer.country вместо исторического (на дату заказа). Симптом: revenue по странам не сходится с финансами; конкретно affected — клиенты, у которых country менялась. Проверка: join `dim_customer` через `valid_from/valid_to` диапазон, сравни с join только по customer_id and `is_current=true`.

> [!question] 6. Что делать с currency conversion расхождением?
> [!success]- Ответ
> Зафиксировать contract: какая fx-rate (daily / monthly avg / month-end / hedge rate). Источник истины — finance team. Документировать в `docs/data-contracts/metrics/`. Один fx-rate использовать во всём pipeline; никогда не «среднее по среднему».

> [!question] 7. Когда status semantics drift нормален и когда — баг?
> [!success]- Ответ
> Нормально: бизнес добавляет новый статус (`shipped`), и неясно, считать ли его revenue. Решает product/finance owner — fixing semantics — это бизнес-задача. Баг: разные команды интерпретируют один и тот же status по-разному без явного contract'а — лечится единым metric catalog.

> [!question] 8. Что в incident report?
> [!success]- Ответ
> (1) Symptom (что не сходится, на сколько); (2) Detection (как обнаружено и кем); (3) Diff-результат (где именно расхождение); (4) Root cause; (5) Fix (что изменено); (6) Contract update; (7) Test added; (8) Action items для prevention. Шаблон в exercises/01.

> Confidence после: __ / 5
