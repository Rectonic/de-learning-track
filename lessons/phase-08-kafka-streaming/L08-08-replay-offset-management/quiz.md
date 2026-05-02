---
quiz_for: L08-08
---

# Quiz — L08-08

> [!question] 1. Что показывают колонки `CURRENT-OFFSET`, `LOG-END-OFFSET`, `LAG` в выводе `kafka-consumer-groups.sh --describe`?
> Confidence: ___/5
>
> > [!success]- Ответ
> > - `CURRENT-OFFSET` — последний committed offset для consumer group на этой partition.
> > - `LOG-END-OFFSET` — high watermark, конец log'а (следующий offset, который будет произведён).
> > - `LAG` = `LOG-END-OFFSET - CURRENT-OFFSET` — сколько сообщений group ещё не прочитала.
> > Если LAG растёт со временем — consumer не успевает или упал.

> [!question] 2. Перечисли 4 формы `--reset-offsets` и для какого сценария каждая.
> Confidence: ___/5
>
> > [!success]- Ответ
> > 1. `--to-earliest` — full replay с самого начала топика. Disaster recovery, новая аналитика.
> > 2. `--to-datetime <ISO>` — replay с конкретного момента wall-clock. Backfill за день.
> > 3. `--to-offset N` — точный offset на partition. Известная позиция «до бага».
> > 4. `--shift-by ±N` — relative shift вперёд/назад. Skip poison message (`+1`) или повтор последних N (`-N`).

> [!question] 3. Почему удаление Spark checkpoint != reset Kafka consumer group offsets?
> Confidence: ___/5
>
> > [!success]- Ответ
> > Spark Structured Streaming **не использует** Kafka consumer groups для tracking. Он хранит offsets в своём checkpoint каталоге. Поэтому `kafka-consumer-groups.sh --reset-offsets` не повлияет на Spark — нужно либо удалить checkpoint dir, либо запустить новый job с `startingOffsets` JSON. Kafka group offsets применимы только к native Kafka consumers.

> [!question] 4. Sink — Parquet append без dedup. Нужно replay'нуть один день. Какой подход безопасен?
> Confidence: ___/5
>
> > [!success]- Ответ
> > **НЕ** делать full reset live job — будут дубли в Parquet. Правильно:
> > 1. Подними parallel batch Spark job с `startingOffsets` + `endingOffsets` для нужного диапазона.
> > 2. Пиши в **новый** temp Parquet path.
> > 3. Validate row count.
> > 4. Overwrite ОДНУ partition (`order_date=X`) или MERGE в Iceberg.
> > 5. Re-run dbt incremental.

> [!question] 5. Когда reset offsets безопасен «сразу», а когда требует parallel pipeline?
> Confidence: ___/5
>
> > [!success]- Ответ
> > **Безопасно сразу:** dev/staging, idempotent sink (Iceberg/Delta MERGE по PK, Postgres ON CONFLICT), acceptable дубли (metric overwrite), group выключена.
> >
> > **Нужен parallel pipeline:** non-idempotent sink (Parquet append без dedup), external side effects (email/payment/Redis), большое stateful processing (dropDuplicates state, window aggregations) — full replay перепишет state неконтролируемо.

---

## После quiz

- Ошибся → перенеси факт в `anki.csv` урока.
- Запиши в `80_Gap Log.md` если сценарий «replay в production» вызвал затруднение.
