# Scenario 02 — rollback под нагрузкой

Цель: натренировать `git revert` вместо `git reset --hard`.

## Шаги

1. На `main` создай файл `dbt/models/staging/stg_orders.sql` с текстом:
   ```sql
   select * from {{ source('retail', 'orders') }}
   ```
   Закоммить: `feat(dbt): add stg_orders staging model`.

2. Сделай «плохое» изменение (имитация инцидента) — добавь нерабочий фильтр:
   ```sql
   select * from {{ source('retail', 'orders') }}
   where channel = 'undefined_column'
   ```
   Закоммить: `feat(dbt): filter orders by channel` (специально без code review).

3. Симулируй сообщение от PagerDuty: «dbt build падает на stg_orders».

4. Откати **через `git revert`**:
   ```bash
   git revert HEAD
   ```
   Откроется редактор. В сообщении напиши: `revert: undo channel filter that broke stg_orders`. Сохрани.

5. Проверь `git log --oneline -3`. Должно быть 3 коммита: оригинал, поломка, revert поломки. Никаких удалённых строк истории.

## Чего НЕ делать

❌ `git reset --hard HEAD~1` + `git push --force` — это **уничтожает** историю. Если ты уже запушил поломку, force-push сломает клоны коллег.

✅ Всегда `git revert <hash>` для общих веток.

## Размышление

- В каком сценарии `git reset --hard` оправдан? *Только локально, на собственной ветке, до push.*
- Что добавить в pre-push hook, чтобы предотвратить forced push в `main`? *См. L03-06.*
