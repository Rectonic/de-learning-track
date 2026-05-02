# Quiz — L06-04 Idempotency & retries

> Confidence до: __ / 5

> [!question] 1. Определи идемпотентность task'а одной фразой.
> [!success]- Ответ
> Повторный запуск с теми же входами оставит систему в том же состоянии. Двойной retry → тот же rowcount, тот же контент.

> [!question] 2. Anti-pattern: `INSERT INTO orders ...` для дневной загрузки. Что не так?
> [!success]- Ответ
> Append без удаления окна. Retry удвоит rows за этот день. Fix: `DELETE WHERE order_date = ds; INSERT ...` атомарно, или MERGE/UPSERT по PK, или `delete_matching` в Parquet.

> [!question] 3. `retries=5` для 401 ошибки. Что неправильно?
> [!success]- Ответ
> Auth — deterministic error, retry не поможет. Только заваливает алерты oncall'у. `retries=0` и поднимай `AirflowFailException` чтобы не retry'илось вообще.

> [!question] 4. Что класть в XCom, что нет?
> [!success]- Ответ
> Класть: идентификаторы (path, run_id), счётчики, status flags. Не класть: DataFrames, большие списки. Если нужно передать данные — пиши в S3, в XCom только путь.

> [!question] 5. `AirflowException` vs `AirflowFailException`?
> [!success]- Ответ
> AirflowException — обычный fail, retry'ится. AirflowFailException — fail без retry, для deterministic errors (auth, schema mismatch, bug).

> [!question] 6. Что значит "scope task'а окном data_interval"?
> [!success]- Ответ
> Все reads/writes — только в пределах [data_interval_start, data_interval_end]. Никаких "сегодня", никаких "TRUNCATE table". Это даёт backfill-safety и idempotency.

> Confidence после: __ / 5
