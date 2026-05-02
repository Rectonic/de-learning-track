# Index Decision Log — шаблон

Каждое создание / удаление индекса — это инженерное решение. Записывай как мини-ADR, чтобы будущий ты или коллега могли понять, почему индекс существует.

---

## ADR-XXXX: idx_orders_completed_ts (partial)

**Дата:** 2026-04-28
**Статус:** Accepted

### Контекст
Запрос «топ-N SKU по выручке за последние N дней» — самый частый в analytics. Запускается каждые 5 минут refresh-таском. Filter: `order_ts >= ... AND status = 'completed'`. Status='completed' покрывает ~85% строк, но поскольку 15% — другие статусы, full index захватывает их зря.

### Альтернативы рассмотрены
1. **btree(order_ts)** — простой, но индексирует все строки, включая cancelled / pending.
2. **btree(order_ts, status)** composite — работает, но порядок не оптимальный (range первым); занимает больше места.
3. **partial(order_ts) WHERE status='completed'** ← выбрано.

### Решение
`CREATE INDEX idx_orders_completed_ts ON orders(order_ts) WHERE status = 'completed';`

### Trade-offs
- **Плюс:** размер ~70% от full index, быстрее на write для cancelled/pending заказов.
- **Минус:** жёсткая привязка к predicate. Если pipeline начнёт фильтровать `status IN ('completed', 'shipped')`, planner индекс не возьмёт.
- **Минус:** забыть про этот индекс при изменении бизнес-логики (добавление нового статуса) — реальный риск.

### Verification
EXPLAIN до: Seq Scan, actual time 4.2s.
EXPLAIN после: Index Scan using idx_orders_completed_ts, actual time 12ms.
Размер: 184 MB vs 312 MB у full.

### Review date
Через квартал — проверить idx_scan, не вырос ли write workload, не появился ли новый status-filter.

---

## ADR-YYYY: твоя следующая запись

Скопируй шаблон выше для каждого индекса в `retail-360-data-platform/docs/index-decision-log.md`.
