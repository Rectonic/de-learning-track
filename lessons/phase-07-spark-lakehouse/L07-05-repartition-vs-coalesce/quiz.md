# Quiz — L07-05 Repartition vs coalesce

> Confidence до: __ / 5

> [!question] 1. `repartition(N)` vs `coalesce(N)` — главные различия?
> [!success]- Ответ
> Repartition: full shuffle, точное N, balanced; может increase или decrease. Coalesce: без shuffle, объединяет соседние partition'ы; только decrease, может быть unbalanced. Coalesce быстрее, но менее предсказуемо по балансу.

> [!question] 2. Перед `write.partitionBy("date")` — что нужно?
> [!success]- Ответ
> `repartition("date")` или `repartition(N, "date")`. Иначе каждый input partition создаст файл в каждой output partition (small files explosion). Разово shuffle цена < долгого read'а потом.

> [!question] 3. Целевой размер Parquet файла?
> [!success]- Ответ
> 128MB-1GB. Меньше — overhead per-file. Больше — медленный read и плохой parallelism. Bronze 128-512MB, Silver 256-512MB, Gold 128-256MB.

> [!question] 4. `coalesce(1)` опасно — почему?
> [!success]- Ответ
> Одна task пишет всё → нет параллелизма → данные через одного executor → OOM или очень slow. Альтернатива: пиши N + compact в отдельном job, или repartition(1) если параллелизм upstream важнее.

> [!question] 5. После heavy filter (50% rows ушло) — coalesce или repartition?
> [!success]- Ответ
> Обычно `coalesce` хватает: partition'ы стали меньше, объединить соседние без shuffle — дёшево. Если данные после filter сильно неравномерные → repartition даст balance, но extra shuffle.

> [!question] 6. `repartitionByRange("date")` для чего?
> [!success]- Ответ
> Range-partitioning по непрерывной колонке: каждый файл охватывает диапазон значений. Reader пропускает файлы если filter `BETWEEN`. Идеально для time-series queries.

> Confidence после: __ / 5
