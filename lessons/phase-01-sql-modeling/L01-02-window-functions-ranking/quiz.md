# Quiz — L01-02 Window functions: ranking

> Confidence до: __ После: __

> [!question] 1. В чём ключевое отличие window function от GROUP BY?
> [!success]- Ответ
> Window function **не коллапсирует** строки: возвращает значение на каждой строке partition'а. GROUP BY — коллапсирует группу в одну строку.

> [!question] 2. Объясни 3 части `OVER (PARTITION BY country ORDER BY revenue DESC)`.
> [!success]- Ответ
> `OVER` — флаг window-функции. `PARTITION BY country` — внутри какой группы считать (по странам отдельно). `ORDER BY revenue DESC` — порядок внутри группы (важен для ranking/lag/lead).

> [!question] 3. Топ-10 клиентов в каждой стране — какая функция?
> [!success]- Ответ
> `row_number()` — если ties не важны и нужно строго 10. `dense_rank()` — если «включить всех с одинаковой выручкой в топ-10».

> [!question] 4. Чем `rank()` отличается от `dense_rank()`?
> [!success]- Ответ
> `rank()` оставляет **дырки** после tied: 1, 2, 2, 4. `dense_rank()` — без дырок: 1, 2, 2, 3.

> [!question] 5. Что такое `ntile(10)`?
> [!success]- Ответ
> Делит строки (упорядоченные по ORDER BY) на 10 равных групп, возвращает номер группы 1–10. Используется для построения децилей (топ-10% клиентов = ntile=1).

> [!question] 6. Что произойдёт без `ORDER BY` в OVER для `row_number`?
> [!success]- Ответ
> Порядок не определён, `row_number()` даст **произвольные** значения. На каждом запуске результат может меняться. Всегда явно указывай ORDER BY, даже если кажется «и так всё одинаково».

> [!question] 7. Можно ли использовать window без `PARTITION BY`?
> [!success]- Ответ
> Да. Тогда вся выборка — одна группа. `SELECT *, row_number() OVER (ORDER BY revenue DESC) FROM customers` — глобальный rank.

> [!question] 8. Где НЕ стоит использовать window?
> [!success]- Ответ
> 1) Если нужен один агрегат для всех строк (SELECT count(*)). 2) Если нужно сократить строки (GROUP BY). 3) Если данные из другой таблицы (JOIN). Window — только когда нужен **per-row** результат с контекстом группы.

> [!question] 9. Как из «топ-N» сделать «вне топ-N» (everyone NOT in top-10)?
> [!success]- Ответ
> Тот же window + `WHERE rk > 10` в финальном SELECT после CTE. Если делать прямо в WHERE с window — нельзя (alias недоступен в WHERE того же SELECT). Нужен CTE.

> [!question] 10. Что значит `partition` в window function?
> [!success]- Ответ
> Группа строк, внутри которой работает функция. Не путать с partitioning в Hive/Postgres (физическое разбиение таблицы) — здесь это **логическая** группа в одном SELECT.
