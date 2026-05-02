# Scenario 01 — атомарные коммиты

Цель: натренировать привычку «один коммит = одна причина».

## Шаги

1. Перейди в `retail-360-data-platform/`.
2. Создай файл `dbt/dbt_project.yml` с минимальным содержимым:
   ```yaml
   name: retail_360
   version: 1.0.0
   profile: retail_360
   ```
3. Создай папку `dbt/models/` (пустую) и `.gitkeep` внутри.
4. Создай файл `ingestion/__init__.py` (пустой).
5. Закоммить **тремя** атомарными коммитами:
   - `feat(dbt): scaffold dbt project`
   - `chore(dbt): add empty models directory`
   - `feat(ingestion): scaffold python package`

## Проверка

```bash
git log --oneline -5
```

Ожидаемое: 3 новых коммита, каждое сообщение ≤ 72 символа, scope явный.

## Анти-пример

❌ Один коммит `update`, в котором `dbt_project.yml`, пустая папка моделей и `__init__.py`. Через месяц никто не поймёт, что это было «scaffold dbt + ingestion».

## Размышление

Запиши в [[80_Gap Log]]: «Был ли соблазн коммитить всё одним `update`? Когда?»
