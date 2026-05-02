# Quiz — L05-10 Lineage investigation

> Confidence до: __ / 5

> [!question] 1. Чем отличаются селекторы `+model`, `model+`, `+model+`?
> [!success]- Ответ
> `+model` — модель и все её ancestors (upstream). `model+` — модель и descendants (downstream). `+model+` — полная цепочка вверх и вниз. Используй `+m` для "что собрать перед моделью", `m+` для "что сломается, если её изменю".

> [!question] 2. Что значит селектор `state:modified+`?
> [!success]- Ответ
> Изменённые модели + downstream от них (через сравнение с baseline `manifest.json`). Основа slim CI: пересобираем только то, что реально могло сломаться.

> [!question] 3. Какие два файла генерирует `dbt docs generate` и что в них?
> [!success]- Ответ
> `manifest.json` — структура проекта (модели, тесты, refs, source code). `catalog.json` — runtime-метаданные из БД (типы колонок, row counts). Сайт `dbt docs serve` рендерит DAG из обоих.

> [!question] 4. С чего начинать расследование "NULL в верхней модели"?
> [!success]- Ответ
> С dbt docs DAG, не с SQL. Найти модель, пройти upstream по рёбрам, в каждом узле проверить наличие/значение проблемной колонки. Точка, где колонка перестаёт быть валидной = горизонт инцидента.

> [!question] 5. NULL-rate растёт линейно, но git blame чист. Класс инцидента?
> [!success]- Ответ
> Upstream data drift — источник стал писать новые значения, не покрытые seed/маппингом. Лечить контрактом (accepted_values test с warn) + защитным left join + coalesce с 'Unknown', плюс эскалация upstream team.

> [!question] 6. Зачем `dbt build --select @model`?
> [!success]- Ответ
> `@m` = upstream от m + downstream от каждого ancestor. Полезно когда хочешь "пересобрать всё окружение модели целиком": модель, всё что её питает, и всё что зависит от тех же источников.

> Confidence после: __ / 5
