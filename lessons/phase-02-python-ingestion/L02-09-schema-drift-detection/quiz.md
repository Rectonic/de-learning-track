# Quiz — L02-09 Schema drift detection

> Confidence до: __ / 5

> [!question] 1. Что такое schema drift?
> [!success]- Ответ
> Изменение структуры/типов источника без явного контракта. Pipeline ожидает X, источник присылает X', и без detection это либо валит downstream, либо пишет правильный вид но неправильные данные.

> [!question] 2. Какие изменения breaking?
> [!success]- Ответ
> Поле удалено, переименовано, тип сужен (int64→int32), optional→required, формат изменился (date string → epoch). Любое из них может сломать downstream.

> [!question] 3. Какие — non-breaking?
> [!success]- Ответ
> Добавлено optional поле, тип расширен (int32→int64), required→optional. Pipeline продолжает работать, downstream может игнорировать новое поле.

> [!question] 4. Где хранить expected schema?
> [!success]- Ответ
> В git как `schemas/orders.v3.json`. PR с изменением — communication event для команды. Не в БД, не в memory, не в `__init__`.

> [!question] 5. Что делать с breaking change в run-time?
> [!success]- Ответ
> Abort run (не пиши в bronze), quarantine batch в `bronze/_drift/<table>/<run_id>/`, alert P1, ждать человека для PR на новую версию схемы.

> [!question] 6. Auto-merge non-breaking — почему нет?
> [!success]- Ответ
> Даже добавленное optional поле — это сигнал: «источник эволюционирует». Хочется иметь changelog и явный merge через PR. Иначе схема дрейфует молча.

> [!question] 7. Чем отличается schema drift от data drift?
> [!success]- Ответ
> Schema: структура/типы (новая колонка, изменён тип). Data: распределение значений (mean/std сильно сдвинулись, но схема та же). Этот урок про schema; data drift — отдельный мониторинг.

> Confidence после: __ / 5
