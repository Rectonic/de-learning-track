---
lesson_code: L02-03
phase: 2
order: 3
title: API client — pagination, timeout, retries
duration_hours: 2.5
prerequisites: [L02-02]
project: P2
artifacts: [src/retail360/clients/api_client.py, tests/test_api_client.py]
tags: [python, api, http, retries, pagination, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Любой реальный ingestion начинается с API. Учебные туториалы пишут `requests.get(url).json()` и идут дальше — production-код добавляет 5–10 защит: timeout, retries с backoff, pagination, rate-limiting, error classification, logging. Этот урок — production-grade паттерн API-клиента, который ты будешь копировать в каждый ingestion job.

## Outcomes

После урока ты можешь:
1. Написать API client с **обязательным** timeout (никогда не дефолтный).
2. Реализовать pagination через cursor / page / offset, generator-based — без загрузки всех страниц в память.
3. Добавить retry с exponential backoff + jitter, с классификацией: retry-able (5xx, 429, network) vs not (4xx).
4. Уважать `Retry-After` header для rate-limit responses.
5. Логировать запросы без secrets (Authorization header не в логах).

## Prerequisites

- [[L02-02-idempotency-and-manifest]] — manifest даёт source_state для incremental.
- [[L02-01-typing-pathlib-logging]] — типы, logger.

## Концепт

> [!abstract] Mental model
> API клиент в production — это **многоуровневая защита** против реальности: сети дрожат, серверы выходят на 503, rate-limit бывает agressive, а pagination отсутствует в documentation. Каждый уровень — отдельная привычка, и пропуск любого ломает pipeline в production через неделю-месяц.

### Уровень 1: Timeout — никогда не None

```python
# Плохо
requests.get(url)

# Хорошо
requests.get(url, timeout=(5, 30))  # (connect, read) seconds
```

Default timeout = `None` = **wait forever**. Один зависший request останавливает весь pipeline. Всегда указывай явный timeout.

### Уровень 2: Retry классификация

| Status / error | Retry? |
|---|---|
| 200, 201, 204 | success, не retry |
| 4xx (400, 401, 403, 404) | **не retry** — это твой баг или authorization |
| 429 (rate limit) | retry с `Retry-After` или backoff |
| 5xx | retry с exponential backoff |
| ConnectionError, Timeout | retry с exponential backoff |
| 502, 503, 504 | retry (gateway / unavailable / timeout) |

> [!warning] Никогда не retry 4xx
> 4xx означает «ты неправильно спрашиваешь». Retry → тратишь rate-limit на гарантированный fail. 400 = bad request, 401 = bad auth (fix credentials), 403 = forbidden (fix permissions), 404 = not found.

### Уровень 3: Exponential backoff + jitter

```python
import random, time

def backoff(attempt: int, base: float = 1.0, cap: float = 60.0) -> float:
    delay = min(cap, base * (2 ** attempt))
    return delay + random.uniform(0, delay * 0.1)  # jitter ±10%
```

Без jitter — все клиенты ретраят одновременно, создавая «thundering herd» на восстановившемся сервере. Jitter раскидывает retries.

### Уровень 4: Pagination — generator-based

```python
def list_orders(client, since: datetime) -> Iterable[dict]:
    cursor = None
    while True:
        params = {"since": since.isoformat(), "limit": 1000}
        if cursor:
            params["cursor"] = cursor
        page = client.get("/orders", params=params).json()
        yield from page["data"]
        cursor = page.get("next_cursor")
        if not cursor:
            return
```

`yield from` — данные не лежат целиком в памяти. Generator работает на 100M записей.

### Уровень 5: Logging без secrets

```python
logger.info("GET %s params=%s", url, {k: v for k, v in params.items() if k not in {"api_key"}})
# headers — никогда не логируй полностью; Authorization обычно там
```

### Чем пользоваться

- `requests` — синхронный, простой, sync code.
- `httpx` — sync + async, лучше типизирован, рекомендую как default.
- `urllib3.util.Retry` — низкоуровневый retry, можно надеть на `requests.Session`.
- `tenacity` — декоратор для retry, гибкий.

В этом уроке: `httpx` + `tenacity`.

## Шаги

1. **`templates/api_client.py`** — Client class с timeout, session, headers, retry decorator.
2. **`templates/pagination.py`** — generator-based paginator.
3. **`templates/test_api_client.py`** — pytest с `respx` (httpx mock) для проверки retry.
4. **`exercises/01-build-orders-client.md`** — упражнение.

## Interactive scenario

> [!warning] Сценарий
> Ingestion job упал ночью. Логи: `requests.exceptions.ConnectionError: HTTPSConnectionPool(host='api.retail360.io', port=443): Max retries exceeded`. Колеа предлагает обернуть всё в `try / except / pass`. Что делаешь?

> [!success]- Решение
> `try / except / pass` маскирует проблему — на следующее утро будет нет данных без alert. Правильные шаги:
> 1. **Классифицируй failure:** ConnectionError = transient (network blip / DNS / rate limit). 200/200/200 для часа до этого — серверу-то ок, проблема была локальная или мгновенная.
> 2. **Добавь retry с exp backoff** на ConnectionError + Timeout + 5xx + 429. Не бесконечно — макс 5 attempts, total budget ~60s.
> 3. **Логируй каждый retry** с attempt #, delay, error type — чтобы в логах было видно «было 4 retries».
> 4. **Метрика на retry count** — если число retries растёт неделю-к-неделе, это сигнал degradation API, нужен ticket к source team.
> 5. **Final raise** — если все retries failed, manifest становится `status='failed'`, Airflow alert, человек разбирается.

## AI prompts

> [!example] Senior review
> «Вот мой API client. Перечисли 5 рисков в production: rate limiting, secret logging, retry-able classification, timeout policy, error budget. Что я мог пропустить?».

> [!example] Threat model
> «Этот client будет дёргать API из CI на каждом PR. Что может пойти не так с auth, rate limiting, costs? 5 рисков и 5 mitigations».

## Quiz

→ [[quiz]]

## Anki

→ `anki.csv`. Deck: `DE::Phase02::Python`.

## External repos

→ [[external-repos]]

## Project artifact

`retail-360-data-platform/src/retail360/clients/api_client.py` — переиспользуется во всех ingestion jobs.

## Exit criteria

- [ ] Каждый HTTP вызов имеет explicit timeout.
- [ ] Retry policy с exponential backoff + jitter, max 5 attempts.
- [ ] 4xx не retry; 5xx, 429, network error — retry.
- [ ] Authorization header не появляется в логах.
- [ ] Pagination generator-based.
- [ ] Test покрывает: success, 5xx → retry success, 4xx → no retry, 429 + Retry-After.

## Spaced repetition

- D1: повтор retry classification table.
- D7: возьми любой API client из работы — есть ли timeout? Есть ли retry? Есть ли logging без secrets?
- D30: проверь rate-limit на проде, есть ли `Retry-After` уважение.
