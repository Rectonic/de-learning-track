# Quiz — L02-06 Bad records и quarantine

> Confidence до: __ / 5

> [!question] 1. Что плохого в `try/except` вокруг каждой строки?
> [!success]- Ответ
> Теряешь bad строки и причину. Pipeline проходит, но ты не знаешь, сколько и почему. Quarantine хранит их с reason — debuggable и retryable.

> [!question] 2. Какие 4 уровня валидации?
> [!success]- Ответ
> 1) Schema (типы, required), 2) Domain (диапазоны, enum), 3) Referential (FK существует), 4) Business (логика). 1+2 в bronze (Python/pydantic), 3+4 в silver/gold (SQL/dbt).

> [!question] 3. Почему bad rows в JSONL, не Parquet?
> [!success]- Ответ
> Parquet требует фиксированную схему. Bad rows как раз нарушают схему — пиши в JSONL (или JSON-string в parquet с extra колонкой `error`).

> [!question] 4. Что в `_validation.json` минимум?
> [!success]- Ответ
> `total`, `good_count`, `bad_count`, `bad_rate`, `reasons: {error_kind: count}`, `started_at/completed_at`, `source_partition`. Это контракт для observability.

> [!question] 5. Threshold pattern — какие пороги ставить?
> [!success]- Ответ
> Зависит от источника. Обычно: <1% — норма (quarantine silently), 1–5% — WARN, 5–20% — alert, >20% — abort run (что-то сильно сломалось).

> [!question] 6. Pydantic v2 vs ручной dict-проверка?
> [!success]- Ответ
> Pydantic: типы, constraints (ge/le/min_length), default coercion, structured `ValidationError` с location. Ручной dict — pyramid of doom + теряется ошибка.

> [!question] 7. Что делать с DataValidationError — retry или нет?
> [!success]- Ответ
> Не retry. Retry того же row даст ту же ошибку. Это `PermanentError`. Quarantine + alert.

> Confidence после: __ / 5
