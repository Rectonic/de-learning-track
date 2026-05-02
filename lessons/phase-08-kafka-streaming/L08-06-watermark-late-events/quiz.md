# Quiz — L08-06 Watermark, late events, windows

> Confidence до: __ / 6

> [!question] 1. Event time vs processing time?
> [!success]- Ответ
> Event time = когда событие произошло (timestamp в payload). Processing time = когда Spark получил. Разница = lag. Streaming aggregations должны работать по event time для корректности.

> [!question] 2. Watermark — что и зачем?
> [!success]- Ответ
> Watermark = max(event_time) - tolerated_delay. Spark не принимает events с event_time < watermark. Без watermark state windows растёт бесконечно → OOM. Watermark = trade-off correctness vs memory.

> [!question] 3. Tumbling vs sliding vs session?
> [!success]- Ответ
> Tumbling: непересекающиеся окна одинаковой длины (5-min batches). Sliding: пересекающиеся (10-min длится, slides каждую 1 min). Session: динамическая длина, закрывается после N min inactivity (click sessions).

> [!question] 4. Output mode для windowed aggregation?
> [!success]- Ответ
> append = окно финализировано (window + watermark прошли). update = окно изменилось этот batch. complete = вся таблица (memory hazard). Production sink → append. Console preview → update.

> [!success]- Ответ продолжение
> Append гарантирует "окно больше не изменится".

> [!question] 5. Late event с event_time < watermark?
> [!success]- Ответ
> DROPPED (silent). Для аудита use `df.observe(...)` или counter side metric. Альтернатива — записать в quarantine sink для review.

> [!question] 6. State exponential growth — типичная причина?
> [!success]- Ответ
> Нет watermark или слишком длинный. State хранит все window-keys forever. Fixes: 1) добавить watermark. 2) понизить cardinality (user_id × 1-min = миллионы entries). 3) увеличить trigger interval.

> Confidence после: __ / 6
