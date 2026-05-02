---
lesson_code: L02-04
phase: 2
order: 4
title: Structured exceptions и retry policy
duration_hours: 1.5
prerequisites: [L02-03]
project: P2
artifacts: [exceptions.py, retry_policy.py]
tags: [python, exceptions, retry, error-handling, taxonomy]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> `except Exception:` ловит всё подряд и теряет информацию. Production pipeline должен **различать** retryable от permanent, expected от unexpected, recoverable от fatal — иначе либо retry-ит баги в коде вечно, либо падает на transient blip. Этот урок даёт таксономию exceptions и переиспользуемую retry policy.

## Outcomes
- Различаешь 4 категории ошибок: `TransientError`, `PermanentError`, `ConfigError`, `DataError`.
- Создаёшь свою иерархию exceptions, наследуясь от базового `Retail360Error`.
- Используешь `from e` для preserving traceback (chain).
- Пишешь retry policy один раз и переиспользуешь через decorator/функцию.
- Знаешь когда НЕ retry (4xx, schema mismatch, missing config).

## Prerequisites
- [[L02-03-api-client-pagination-retries|L02-03]] — `TransientError`/`PermanentError` уже видел.

## Map к каркасу
- [[01_COURSE_MAP]] Phase 2.
- [[03_REINFORCEMENT_SYSTEM]] — `failure-mode` карточки про что НЕ retry.

## Концепт

> [!abstract] Mental model
> Exception — это сообщение для **caller-а**: «что случилось и что с этим делать». Если caller не может различить retryable от permanent — он либо retry-ит баги, либо падает на blip-е. Поэтому exceptions образуют **дерево** по семантике, а retry policy решает на уровне типа: «что делать с TransientError».

### Таксономия

```
Retail360Error                  # base — never raise directly
├── TransientError              # retry helps: 5xx, network blip, deadlock, lock timeout
│   ├── APIError5xx
│   ├── NetworkError
│   └── DBLockTimeout
├── PermanentError              # retry won't help: 4xx, bad schema, contract violation
│   ├── APIError4xx             # 400/401/403/404 — твой баг или auth
│   ├── DataValidationError     # row failed schema — quarantine, не retry
│   └── ContractViolation       # downstream contract broken — alert, не retry
├── ConfigError                 # before any work: missing env, bad URL → fail fast
└── BudgetExceeded              # retry budget исчерпан — bail out
```

### Принципы

1. **Базовый класс** — `Retail360Error(Exception)`. Все свои exceptions наследуются. Caller может `except Retail360Error` и поймать только свои, но не KeyboardInterrupt/SystemExit.
2. **Не глотай traceback.** При перезаваливании используй `raise NewError("ctx") from e` — оригинал виден в traceback (`The above exception was the direct cause of...`).
3. **Информация в exception.** Не `raise PermanentError("404")`, а `raise APIError4xx(status=404, url=url, body_excerpt=text[:200])` — caller получает структуру, не строку.
4. **Retry — решение caller-а, не raiser-а.** Низкий уровень сигнализирует «это transient», retry policy наверху решает сколько раз и как ждать.
5. **Fail fast на ConfigError.** Если env переменная отсутствует — exception в `__init__`, до первого API вызова. Pipeline валится при старте, а не через 5 retry-ев.

### Retry policy как объект

Не размазывай retry-логику по всему коду. Один `RetryPolicy` объект, переиспользуемый:

```python
@dataclass(frozen=True)
class RetryPolicy:
    max_attempts: int = 5
    initial_wait_s: float = 1.0
    max_wait_s: float = 30.0
    jitter_s: float = 2.0
    retry_on: tuple[type[Exception], ...] = (TransientError,)
```

Тогда `@retry_policy.apply` или `for attempt in retry_policy:` — и логика однообразна.

## Шаги
1. `templates/exceptions.py` — иерархия с базовым `Retail360Error`.
2. `templates/retry_policy.py` — `RetryPolicy` dataclass + `apply` decorator поверх tenacity.
3. Запусти `pytest test_exceptions.py` — проверка traceback chain и классификации.

## Interactive scenario

> [!warning] Scenario
> Pipeline начинает падать с `KeyError: 'price'` в parse-функции. В traceback видно `tenacity.RetryError`. Что значит, что произошло?

> [!success]- Разбор
> `tenacity.RetryError` оборачивает финальную exception после исчерпания retry. Кто-то поставил `retry=retry_if_exception_type(Exception)` — и теперь баг в parse-коде ретрается 5 раз вместо мгновенного падения. Фикс: `retry_if_exception_type((TransientError,))` — узкий список. `KeyError` — это `DataValidationError` или просто bug, не transient.

## AI prompts

> [!example] Sanity check
> «У меня класс ошибок: TransientError, PermanentError, ConfigError. Я ловлю `except Exception` в main loop и пишу в лог. Что я ловлю случайно? Какой минимальный refactor?»

## Quiz
[[L02-04-structured-exceptions-retry-policy/quiz|Quiz: 6 вопросов]]

## Anki
[[L02-04-structured-exceptions-retry-policy/anki.csv|anki.csv]] — deck `DE::Phase02::Python`.

## External repos
[[L02-04-structured-exceptions-retry-policy/external-repos|external-repos.md]]

## Project artifact
В репо `retail-360-data-platform`: `src/retail360/errors.py` + `src/retail360/retry.py` — переиспользуются всеми ingestion модулями.

## Exit criteria
- [ ] Иерархия exceptions написана и используется в API client из L02-03.
- [ ] `RetryPolicy` объект применяется через decorator.
- [ ] `from e` chain в каждом re-raise.
- [ ] Тесты проверяют, что `PermanentError` не retry-ится.

## Spaced repetition
- D1: иерархия — что куда.
- D7: `from e` vs голый `raise NewError`.
- D30: на ревью PR — где `except Exception:` спрятался.
