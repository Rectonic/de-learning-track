# Quiz — L02-03 API client

> Confidence до: __ / 5

> [!question] 1. Default timeout в requests/httpx?
> [!success]- Ответ
> None — wait forever. Один зависший request останавливает pipeline. Всегда указывай явный timeout: `(connect, read)` tuple, например `(5, 30)`.

> [!question] 2. Какие HTTP статусы стоит retry?
> [!success]- Ответ
> 5xx (server errors), 429 (rate limit, с Retry-After), ConnectionError, Timeout, 502/503/504 (gateway). НЕ retry: 4xx (это твой баг — bad request, auth, permissions, not found).

> [!question] 3. Зачем jitter в backoff?
> [!success]- Ответ
> Без jitter — все клиенты ретраят одновременно после восстановления сервера → thundering herd → снова перегрузка. Jitter (±10%) раскидывает повторы.

> [!question] 4. Как делать pagination правильно?
> [!success]- Ответ
> Generator-based — `yield from page['data']` и продолжать, пока есть `next_cursor`. Не загружать всё в память. Работает на 100M записей одинаково как на 100.

> [!question] 5. Что логировать, что НЕ логировать?
> [!success]- Ответ
> Логировать: метод, url, status, attempt, duration. НЕ логировать: Authorization header, api keys, query params со secret/token, тело ответа целиком (PII risk).

> [!question] 6. Что делать с 429 (rate limit)?
> [!success]- Ответ
> Сначала проверить header `Retry-After` (секунды или HTTP-date). Если есть — wait именно столько. Если нет — exponential backoff. Если 429 повторяется — снизить concurrency / batch size.

> [!question] 7. requests vs httpx vs aiohttp?
> [!success]- Ответ
> requests — sync, проверенный, default-выбор. httpx — sync + async, лучше типизирован, modern, рекомендую. aiohttp — только async, для high-concurrency. Для DE — httpx покрывает 95%.

> [!question] 8. Retry budget — что это?
> [!success]- Ответ
> Лимит total time/attempts на одну операцию. Например max 5 attempts ИЛИ max 60 sec. Без budget retry может бесконечно блокировать pipeline на degraded API. Budget = guard rail.

> Confidence после: __ / 5
