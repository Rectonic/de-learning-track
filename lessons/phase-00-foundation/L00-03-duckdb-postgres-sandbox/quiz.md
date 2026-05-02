# Quiz — L00-03 DuckDB и Postgres локально

> Confidence до квиза (1–5): __
> Confidence после квиза (1–5): __
> Ошибки переноси в `anki.csv` и в `80_Gap Log.md`.

> [!question] 1. Какое главное архитектурное отличие хранения данных между Postgres и DuckDB?
> [!success]- Ответ
> Postgres хранит **по строкам** (row-oriented), DuckDB — **по колонкам** (columnar). Это меняет, что быстро: row-format быстрее достаёт «всё про одну строку» (OLTP), columnar быстрее агрегирует одну колонку по миллионам строк (OLAP).

> [!question] 2. Что значит, что DuckDB — embedded?
> [!success]- Ответ
> DuckDB живёт **внутри твоего процесса** (Python, CLI, R), без отдельного сервера. Один файл `.duckdb` или вообще in-memory. Нет порта, нет демона, нет авторизации — это библиотека, а не сервис.

> [!question] 3. Что означают 4 буквы ACID?
> [!success]- Ответ
> **A**tomicity (всё или ничего), **C**onsistency (инварианты сохранены), **I**solation (параллельные транзакции изолированы), **D**urability (после COMMIT не теряется).

> [!question] 4. Что такое MVCC и почему он важен для DE?
> [!success]- Ответ
> Multi-Version Concurrency Control — несколько версий одной строки сосуществуют, читатели видят согласованный snapshot, не блокируя писателей. Для DE важно: long-running аналитический SELECT не «вешает» приложение, которое в этот момент пишет orders.

> [!question] 5. Какой запрос быстрее в DuckDB по 100M строк Parquet: `SELECT * FROM t WHERE id = 5` или `SELECT avg(amount) FROM t`?
> [!success]- Ответ
> **`SELECT avg(amount)`** — DuckDB прочитает только колонку `amount`. Запрос с `SELECT *` достаёт все колонки → больше IO. Это противоположно интуиции из строковых БД, где single-row lookup всегда быстрее.

> [!question] 6. Почему мы держим в курсе обе БД, а не одну?
> [!success]- Ответ
> Они моделируют **разные слои реальной архитектуры**: Postgres симулирует OLTP-источник (как product DB), DuckDB симулирует OLAP-движок над озером (как Athena/Trino). В Phase 04+ ты будешь зеркалить данные из Postgres в Parquet и читать DuckDB.

> [!question] 7. Что произойдёт, если в running контейнере Postgres сделать `make down` без флага сохранения тома?
> [!success]- Ответ
> Контейнер удалится, но **именованный volume сохранит данные** (если он не anonymous). При `make up` снова — данные вернутся. Если volume был anonymous (без имени) — данные потеряны. В нашем compose volumes именованные.

> [!question] 8. Почему мы используем `postgres:16-alpine`, а не `postgres:latest`?
> [!success]- Ответ
> 1) **Pin версии** — воспроизводимость: `latest` завтра может оказаться 17. 2) **Alpine** — образ ~80 MB вместо 380 MB, быстрее pull в CI. Цена alpine — иногда glibc-зависимости не работают, но для базового PG этого хватает.

> [!question] 9. Как DuckDB прочитает Parquet прямо с MinIO без копирования?
> [!success]- Ответ
> Через расширение `httpfs`: `INSTALL httpfs; LOAD httpfs;` + `SET s3_endpoint='localhost:9000'; SET s3_access_key_id='...'; SET s3_use_ssl=false;` → потом `SELECT * FROM read_parquet('s3://bucket/path/*.parquet')`. Это fundamental трюк: lakehouse-симуляция без облака.

> [!question] 10. Аналитик пишет: «положу в Postgres 800M строк сырых событий за месяц». Что ответишь?
> [!success]- Ответ
> Postgres справится по объёму, но **аналитические запросы по 800M станут медленными** (минуты на агрегацию). Правильный подход: события идут в Parquet (озеро), DuckDB/Athena/Spark читает озеро. Postgres держит **агрегаты** или **самые свежие N дней** для оперативки.
