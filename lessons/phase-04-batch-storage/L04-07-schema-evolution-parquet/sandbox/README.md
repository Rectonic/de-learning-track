# Sandbox — L04-07 Schema evolution lab

## Файлы
- `templates/schema_evolution_lab.py` — 3 partitions с разной schema, unified read.

## Run
```bash
python templates/schema_evolution_lab.py
```

Видишь:
- Schema reflects unified set: order_id, amount_cents (int64), coupon_code, tax_cents.
- Старые partitions имеют null для coupon_code/tax_cents.
- amount_cents auto-widened от int32 → int64.
