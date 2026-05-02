# Cost estimate — Retail 360 S3

Исходники:
- Raw zone — JSON events, ~3 GB/день, 365 дней retention.
- Silver zone — Parquet partitioned, ~1 GB/день, 90 дней hot, потом archive.
- Gold zone — dbt aggregations, ~50 MB/день, hot всегда.
- Athena results — temporary, expire 7 дней.

## Lifecycle стратегия

| Zone | 0–30 дней | 30–90 | 90–365 | 365+ |
|---|---|---|---|---|
| raw | Standard | IA | Glacier IR | Deep Archive |
| silver | Standard | IA | Delete | — |
| gold | Standard всегда | — | — | — |
| athena-results | Standard 7d → expire | — | — | — |

## Подсчёт месячного cost (steady-state после первого года)

### Raw (1095 GB × 365 дней data + старшие)
- 0–30d: 90 GB × $0.023 = **$2.07**
- 30–90d: 180 GB × $0.0125 = **$2.25**
- 90–365d: 825 GB × $0.004 = **$3.30**
- 365+d (Deep Archive, ~3 года накопленных): ~3000 GB × $0.00099 = **$2.97**
- Subtotal: **~$10.59/мес**

Vs всё Standard: 4920 GB × $0.023 = **$113/мес**. Экономия ~90%.

### Silver (90 GB live + 0 archive)
- 0–30d: 30 GB × $0.023 = **$0.69**
- 30–90d: 60 GB × $0.0125 = **$0.75**
- Subtotal: **~$1.44/мес**

### Gold (~18 GB × $0.023 × all-time hot)
- **~$0.41/мес**

### Athena results (negligible, < 1 GB)

### Запросы (Athena scan)
- 100 queries/день × 200 MB scanned avg = 600 GB/мес.
- 0.6 TB × $5 = **$3/мес**.

### **Total ~$15.50/мес.**

## Минусы и риски

1. **Glacier retrieval cost** при backfill: 825 GB × $0.03 = $24.75 (один раз). Закладывается отдельно.
2. **Deep Archive lag** — retrieve до 12 часов. Для compliance audit ОК, для backfill — медленно.
3. **Min storage duration**: data залитая и удалённая в первые 90 дней (Glacier) платит за weekly minimum. Защита: lifecycle тестируется на dev.

## Чего НЕТ в этом расчёте

- NAT Gateway / VPC Endpoints (если используются для приватных AWS calls).
- Glue crawlers (мы используем partition projection в L09-04 — $0).
- CloudWatch logs (зависит от объёма, обычно <$5/мес для DE pipeline).
- Secrets Manager: 1-2 секрета × $0.40 = $0.80.

**Итого по фазе 9 (steady-state Retail 360 dev):** **~$17–20/мес**.
