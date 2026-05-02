# Quiz — L03-02 docker compose

> Confidence до: __ / 5

> [!question] 1. `depends_on: [db]` — что недостаточно?
> [!success]- Ответ
> Просто `depends_on` ждёт только process start, не readiness. App запустится до того, как Postgres готов. Нужен `condition: service_healthy` плюс healthcheck в db сервисе.

> [!question] 2. pg_isready — зачем?
> [!success]- Ответ
> Утилита, проверяющая что Postgres готов принимать connections. В healthcheck: `test: ["CMD", "pg_isready", "-U", "postgres"]`. Кладёт правильный сигнал когда DB реально ready.

> [!question] 3. Named volume vs anonymous volume?
> [!success]- Ответ
> Named — `postgres_data:/var/lib/postgresql/data`, managed by Docker, переживает up/down. Anonymous — `:/var/lib/postgresql/data` без имени, теряется неконтролируемо. Используй named.

> [!question] 4. compose.yml vs compose.override.yml?
> [!success]- Ответ
> compose.yml — общий, в git. override — local-only (debug ports, host bind mounts), в .gitignore. Compose автоматически мержит при `up`.

> [!question] 5. Как сервисы видят друг друга?
> [!success]- Ответ
> По имени сервиса в общей сети: `postgresql://postgres:5432/...` (не localhost!). Compose создаёт сеть `<project>_default`, DNS resolution встроен.

> [!question] 6. `docker compose down` vs `down -v`?
> [!success]- Ответ
> down — останавливает и удаляет containers, но volumes остаются. `-v` дополнительно удаляет volumes — wipe. Используй `-v` когда нужен чистый state.

> [!question] 7. Зачем healthcheck для самого app?
> [!success]- Ответ
> Чтобы load balancer/orchestrator знал, что app готов принимать запросы. Для dev часто не критично, но в production обязательно. В compose — для зависимых сервисов в стеке.

> Confidence после: __ / 5
