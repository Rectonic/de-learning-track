# Dedup decision tree

Используй когда сталкиваешься с дублями в новой таблице. Идти по дереву — фиксировать решение в `docs/data-contracts/dedup-rules.md`.

```
Есть ли уникальный business key?
│
├─ Нет ─→ ОСТАНОВИСЬ. Договорись с источником / бизнесом, что считать ключом.
│         Без ключа dedup невозможен; любая попытка = угадывание.
│
└─ Да ─→ Сколько строк на ключ обычно?
   │
   ├─ Всегда ровно 1 ─→ Дублей нет. Если возникают — ingestion bug, не dedup в DWH.
   │
   ├─ Иногда > 1, все строки идентичны ─→ EXACT dup.
   │   Решение: SELECT DISTINCT *, либо unique constraint в bronze.
   │
   └─ Иногда > 1, строки отличаются ─→ Чем отличаются?
      │
      ├─ Только loaded_at / source_id ─→ SOFT dup.
      │   Tiebreaker: loaded_at DESC, source_priority ASC.
      │
      ├─ Отличается updated_at + бизнес-поля (status, amount) ─→ LATE UPDATE.
      │   Tiebreaker: updated_at DESC, loaded_at DESC.
      │   Дополнительно: рассмотри SCD2 (см. L01-06), если история нужна.
      │
      └─ Отличаются бизнес-поля БЕЗ обновления updated_at ─→ CONFLICTING.
          ЭТО НЕ ДУБЛЬ — это конфликт версий. ROW_NUMBER замолчит проблему.
          Решение: bypass dedup в DQ alert + бизнес-эскалация:
          (1) source priority как временная мера,
          (2) починить ingestion, чтобы один источник был authoritative.
```

## Шаблон записи в `docs/data-contracts/dedup-rules.md`

```markdown
### Table: bronze.orders

**Business key:** order_id
**Dedup at:** silver layer (см. dbt model `silver.orders`)
**Tiebreaker chain:**
1. `updated_at DESC`
2. `loaded_at DESC`
3. `source_priority ASC` (kafka=1, erp=2, csv=3)
4. `source_id ASC` (детерминистский фоллбэк)

**Conflicting policy:**
- Если `COUNT(DISTINCT amount_cents) OVER (PARTITION BY order_id, updated_at) > 1`
- → INSERT в `data_quality_alerts` с rule = `dedup.conflicting_amount`
- → SLA: расследовать в течение 24 часов

**Owner:** data platform team
**Last reviewed:** 2026-04-28
```
