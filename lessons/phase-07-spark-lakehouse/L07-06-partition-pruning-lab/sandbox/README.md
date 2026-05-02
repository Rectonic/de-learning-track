# Sandbox — L07-06

```bash
python templates/partitioned_read.py
```

Генерирует partitioned dataset (3 региона × 30 дней) и запускает 4 запроса. Для каждого читай `explain(True)`:

- **Q1 equality** → `PartitionFilters: [..., (order_date = 2026-04-15)]` ← pruning работает.
- **Q2 function** → `PartitionFilters: []` ← сломано через `year(...)`.
- **Q3 multi-level** → `PartitionFilters` содержит и region, и order_date — открывается одна директория.
- **Q4 cast** → `PartitionFilters: []` ← cast ломает pruning.

## Acceptance

- [ ] Видишь разницу между Q1 и Q2 в `PartitionFilters`.
- [ ] Понимаешь, почему `year(order_date) = 2026` ломает pruning.
- [ ] Можешь переписать Q2 в range-форму: `order_date >= '2026-01-01' AND order_date < '2027-01-01'`.
- [ ] Multi-level partition (Q3) открывает ровно одну директорию.
