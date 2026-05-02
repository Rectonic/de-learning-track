# Quiz — L02-04 Structured exceptions

> Confidence до: __ / 5

> [!question] 1. Зачем свой базовый класс `Retail360Error`?
> [!success]- Ответ
> Чтобы `except Retail360Error:` ловил только свои ошибки и не съедал `KeyboardInterrupt`, `SystemExit`, баги вроде `AttributeError`. Узкий catch ≠ broad `except Exception`.

> [!question] 2. `raise NewError("...")` vs `raise NewError("...") from e`?
> [!success]- Ответ
> Без `from e` traceback теряет оригинал — debugging становится труднее. С `from e` Python печатает «The above exception was the direct cause of...» и оба traceback видны.

> [!question] 3. Почему 4xx — `PermanentError`, а не retryable?
> [!success]- Ответ
> 4xx = «ты неправильно сформировал запрос или у тебя нет прав». Retry того же запроса даст ту же ошибку. Это твой баг (bad payload, expired token, missing permission) — нужно фиксить, не retry.

> [!question] 4. Где raise `ConfigError` — в начале pipeline или при первом использовании config?
> [!success]- Ответ
> В начале (fail fast). Если `RETAIL360_API_KEY` отсутствует — exception в `Settings.from_env()` при старте, не на 1000-й строке после 30 минут работы.

> [!question] 5. `tenacity.RetryError` появляется в логах. Что это значит?
> [!success]- Ответ
> Retry budget исчерпан, последняя попытка упала. Это сигнал: либо API долго лежит (legitimate fail — alert), либо ты ретраишь то, что не должен (bug в `retry_if_exception_type`).

> [!question] 6. Почему retry policy — отдельный объект, а не каждый раз inline `@retry(...)`?
> [!success]- Ответ
> DRY + единая точка изменения. Когда нужно поменять max_attempts с 5 на 3 для всего pipeline — меняешь в одном месте. Inline-варианты разъезжаются.

> Confidence после: __ / 5
