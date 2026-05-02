# Anki master deck

`master.tsv` собирается скриптом `build_anki_master.py` из всех `lessons/**/anki.csv`.

## Импорт

1. Открой Anki.
2. File → Import → выбери `master.tsv`.
3. **Field separator: Tab**. **Allow HTML in fields: ON**.
4. Type: Basic.
5. Field mapping:
   - GUID → GUID (Anki поддерживает поле `guid` для дедупликации).
   - Front → колонка 4.
   - Back → колонка 5.
   - Tags → колонка 6.
6. Deck: оставь пустым; deck определяется колонкой 2 (`DE::PhaseXX::topic`) благодаря префиксу `::` в иерархии.

## Регенерация

```bash
python anki/build_anki_master.py
```

Скрипт проверяет:
- Уникальность `guid` среди всех уроков.
- Ровно 6 tab-separated колонок в каждой строке.

## Типы карточек

См. [[03_REINFORCEMENT_SYSTEM]]. Используем 4 типа:
- `recall` — голое определение/синтаксис.
- `discrimination` — «X vs Y, в чём разница».
- `application` — «как ты решил бы такую задачу».
- `failure-mode` — «что сломается, если…».
