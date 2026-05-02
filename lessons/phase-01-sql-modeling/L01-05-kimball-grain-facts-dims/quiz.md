# Quiz — L01-05 Kimball: grain, facts, dimensions

> Confidence до: __ После: __

> [!question] 1. Что такое grain fact-таблицы?
> [!success]- Ответ
> Объявление, **что значит одна строка**: «one row per order line per day». Без явного grain невозможно избежать двойного счёта.

> [!question] 2. Fact vs dimension — простыми словами?
> [!success]- Ответ
> Fact — событие или измерение (что произошло, сколько). Dimension — контекст (кто, где, что за продукт). Звезда: fact в центре, dim'ы вокруг через FK.

> [!question] 3. Зачем surrogate key в dim?
> [!success]- Ответ
> Чтобы поддерживать SCD type 2: один natural ID может иметь несколько версий с разными surrogate. Fact ссылается на surrogate, который соответствует версии на момент события.

> [!function] 4. Типы SCD?
> [!success]- Ответ
> Type 0 (никогда не меняем), Type 1 (перезапись, теряем историю), Type 2 (валидные интервалы + is_current — стандарт), Type 3 (две колонки: old/new), Type 4 (история отдельно), Type 6 (комбинация). В DE-стандарт — Type 2.

> [!question] 5. Зачем dim_date?
> [!success]- Ответ
> Калькулировать «продажи по неделям ISO с праздниками» в каждом запросе невозможно. dim_date с pre-computed year/quarter/iso_week/is_weekend — стандарт. Один раз создаёшь — везде используешь.

> [!question] 6. Star vs OBT — когда что?
> [!success]- Ответ
> Star — когда dim'ы меняются, метрики переиспользуются BI-командами, BI-движок star-friendly. OBT — read-only OLAP (Snowflake/DuckDB/BigQuery), фиксированный dashboard, выигрыш на отсутствии joins.

> [!question] 7. Почему «3 разные команды показывают разный revenue» — типично?
> [!success]- Ответ
> Разный grain (по placed/shipped/delivered), разное включение (с возвратами/без), разные timezone, разные фильтры (cancelled). Лечится metric catalog'ом.

> [!question] 8. Каноничная форма декларации grain?
> [!success]- Ответ
> «One row per [сущность] per [время] per [группировка]». Например: «One row per order line per day per store».

> [!question] 9. Что должно быть в metric catalog?
> [!success]- Ответ
> Имя метрики, формула SQL, фильтры (что включаем/исключаем), grain, owner-команда, использующие dashboard'ы. Это «Wikipedia метрик» компании.

> [!question] 10. Почему dim_customer часто SCD type 2, а dim_product — Type 1?
> [!success]- Ответ
> Customer переезжает (нужно знать страну на момент заказа). Product категория обычно не меняется (если меняется — это ошибка каталога, не настоящее изменение). Это эвристика, проверяй по бизнес-логике.
