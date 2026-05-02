# Quiz — L03-03 Volumes & networks

> Confidence до: __ / 5

> [!question] 1. Named volume vs bind mount — когда что?
> [!success]- Ответ
> Named — для production data (Postgres, MinIO state). Bind — для dev workflow (mount твоего src/ внутрь). На macOS/WSL bind даёт I/O penalty.

> [!question] 2. Что такое writable layer?
> [!success]- Ответ
> Тонкий слой поверх immutable image, куда пишет process в контейнере. Удаляется при `docker rm`. Поэтому state нужно класть в volumes.

> [!question] 3. Зачем tmpfs?
> [!success]- Ответ
> Mount в RAM. Для секретов в runtime — данные не остаются на диске. Для CI tests — быстрый, не персистентный sandbox.

> [!question] 4. Network bridge vs host?
> [!success]- Ответ
> Bridge (default) — изолированная сеть, port forwarding явный. Host — контейнер использует host network — теряет isolation, port conflicts. Не используй без причин.

> [!question] 5. Что такое ADR?
> [!success]- Ответ
> Architectural Decision Record — короткий markdown с context/decision/consequences для одного выбора. История решений, не тонущая в commit messages.

> [!question] 6. `docker volume prune` — что делает?
> [!success]- Ответ
> Удаляет все volumes, не используемые ни одним container. Опасно если у тебя dev-volumes с данными от прошлого compose.

> Confidence после: __ / 5
