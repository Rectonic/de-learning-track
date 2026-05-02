# Quiz — L02-07 Parquet с pyarrow

> Confidence до: __ / 5

> [!question] 1. CSV vs Parquet — основное отличие хранения?
> [!success]- Ответ
> CSV: row-major (читаешь файл — читаешь все колонки, нет типов). Parquet: column-major + row groups + типизирован → колоночная фильтрация и pruning.

> [!question] 2. Почему `pa.Table.from_pylist(rows)` без schema опасно?
> [!success]- Ответ
> Schema inferring нестабилен с None-ами и mixed types. Один файл получит `null` тип, другой — `timestamp`. Reader падает. Всегда передавай explicit `pa.schema`.

> [!question] 3. Когда CSV/JSONL уместен?
> [!success]- Ответ
> Debugging (cat | head), quarantine (произвольная схема), маленькие семплы для не-DE людей, source from vendor. Не для analytics queries.

> [!question] 4. Что такое row group?
> [!success]- Ответ
> Блок строк (~128 MB по default), у которого свои min/max statistics. Reader skip-ает row group целиком, если фильтр не пересекается с диапазоном — pruning.

> [!question] 5. Snappy vs zstd?
> [!success]- Ответ
> Snappy — быстрый decompress, хороший default для горячих данных. zstd (level 3) — лучше ratio, чуть медленнее, для cold archive / редко читаемого.

> [!question] 6. Dictionary encoding — когда полезен?
> [!success]- Ответ
> Для колонок с низкой кардинальностью (статусы, страны, валюты). Pyarrow включает по default. Размер файла снижается в разы; full scan на такой колонке быстрее.

> [!question] 7. Atomic write parquet — зачем?
> [!success]- Ответ
> Без atomic reader может прочитать половину parquet (footer ещё не дописан) и упасть с corrupted footer. `tmp + rename` гарантирует видимость только полного файла.

> Confidence после: __ / 5
