# Quiz — L07-09 Delta Lake

> Confidence до: __ / 5

> [!question] 1. Структура `_delta_log/`?
> [!success]- Ответ
> JSON commits `000000.json`, `000001.json` (diff per commit: added/removed files, metadata). Каждые 10 commits — checkpoint в Parquet (snapshot всех актуальных файлов). Reader: checkpoint + последующие JSON.

> [!question] 2. OPTIMIZE с ZORDER — что делает?
> [!success]- Ответ
> Compacts мелкие файлы + пересортировывает данные по указанным колонкам, чтобы min/max-stats files совпадали с frequent filter columns. Multi-column locality. Pruning эффективнее на range queries.

> [!question] 3. Change Data Feed — формат вывода?
> [!success]- Ответ
> `table_changes(...)` возвращает строки + `_change_type`: insert, update_preimage (старая версия), update_postimage (новая), delete. Streaming downstream читают diff между версиями.

> [!question] 4. VACUUM с RETAIN — зачем 168 HOURS минимум?
> [!success]- Ответ
> Защита от concurrent readers / time travel. Если удалить файлы которые ещё может читать долго работающий query или time travel — повредишь снимки. 7 дней — default safety threshold.

> [!question] 5. Iceberg vs Delta — когда Delta?
> [!success]- Ответ
> Databricks managed или Spark-only стек. Mature CDC через Change Data Feed. Сильный ecosystem от Databricks (Unity Catalog, Auto Loader). Когда multi-engine критично или AWS Athena native — Iceberg.

> Confidence после: __ / 5
