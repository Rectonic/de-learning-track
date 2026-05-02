# Quiz — L06-02 TaskFlow API

> Confidence до: __ / 5

> [!question] 1. Что делает декоратор `@task`?
> [!success]- Ответ
> Превращает Python-функцию в Airflow task. Возвращаемое значение автоматически кладётся в XCom; аргументы — автоматически pull'ятся из XCom upstream'а. Зависимости выводятся из вызовов функций.

> [!question] 2. Граница: что в XCom, что нет?
> [!success]- Ответ
> XCom: идентификаторы (ID, путь к файлу, count, status). Не XCom: DataFrame, большие списки, бинарные блобы. Лимит ~48KB. Большие данные → пиши в S3, возвращай путь.

> [!question] 3. Что такое `.expand()` и когда его использовать?
> [!success]- Ответ
> Dynamic Task Mapping: запускает task N раз параллельно по одному на элемент списка. Удобно для часовых партиций, per-shard processing. Лимит — `core.max_map_length` (default 1024).

> [!question] 4. Почему не возвращать pandas DataFrame из `@task`?
> [!success]- Ответ
> XCom сериализует в JSON и хранит в metadata DB. DataFrame пухлый → переполнение поля bytea → DAG падает. Сохрани parquet в storage, верни путь.

> [!success] 5. Когда лучше classic Operator вместо `@task`?
> [!success]- Ответ
> Когда уже есть готовый operator (BashOperator, SQLExecuteQueryOperator, S3KeySensor, KubernetesPodOperator). Не переписывай в `@task` ради единообразия — это шаг назад.

> [!question] 6. Как TaskFlow выводит граф зависимостей?
> [!success]- Ответ
> Из вызовов: `task_b(task_a())` означает `a >> b`. Никаких явных `>>` не нужно. Множественные зависимости — через несколько аргументов: `task_c(task_a(), task_b())`.

> Confidence после: __ / 5
