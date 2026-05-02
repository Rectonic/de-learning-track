# Quiz — L11-02

> Confidence до: __/5  →  после: __/5

> [!question] 1. ADR vs Design Doc vs RFC — назначение каждого.

> [!success]- Ответ
> - **ADR**: фиксирует **выбор** между альтернативами. 1-2 страницы. Read-only после approval. "Мы выбрали X, отказались от Y, пересмотрим если Z".
> - **Design Doc**: описывает **реализацию** выбранного решения. 5-20 страниц. Iterative.
> - **RFC** (Request For Comments): pre-decision дискуссия с командой. Заканчивается ADR'ом.
> ADR — самый стабильный артефакт, главный для capstone defense.

> [!question] 2. Ты пишешь ADR-0010 Iceberg. Что обязательно должно быть в секции Alternatives?

> [!success]- Ответ
> Минимум 2 альтернативы рассматривались (иначе это не выбор):
> - **Delta Lake** — отказ потому что vendor-lock на Databricks для лучшей perf, наша compute = AWS-native.
> - **Parquet only** — отказ потому что не поддерживает DELETE/MERGE для GDPR (F7), нет atomic schema evolution.
> Каждая с **конкретной** причиной отказа, не "плохой".

> [!question] 3. Что такое "trigger to revisit" и почему важно?

> [!success]- Ответ
> Условие, при наступлении которого ADR подлежит пересмотру. Пример: "если monthly Athena cost > $1000 в течение 3 мес подряд OR query p95 latency > 30s".
> **Зачем:** ADR — read-only после approval, чтобы не переписывать историю. Но constraints меняются. Trigger даёт legitimate path к новому решению, не "опять переписали потому что новый человек пришёл".
> **Bad trigger:** "если станет плохо" (subjective, никто не пересмотрит).
> **Good trigger:** numeric + временной интервал (защита от транзиентных скачков).

> [!question] 4. ADR без секции Consequences — что не так?

> [!success]- Ответ
> Скрывает trade-offs. Любое решение имеет **negative consequences** (acceptable trade-offs) — без их списка ADR выглядит как "X — лучшее во всём", что false и не помогает будущему читателю калибровать ожидания.
> Пример Iceberg negative: "стартовая op complexity (compaction, snapshot retention), требует знаний про catalog (Glue), warmup для команды".
> Без negative — неполный ADR, signal плохого engineering judgement.

> [!question] 5. ADR должен быть verifiable. Что это значит?

> [!success]- Ответ
> Решение оказалось правильным или нет — должно быть проверяемо метрикой.
> Пример для ADR-0011 Athena: "query cost < $500/мес, p95 < 30s, partition pruning ≥ 90% scans". Эти метрики — observable (CloudWatch/Athena workgroup metrics).
> Если 6 мес метрика не достигнута → trigger revisit. Без verification ADR — "мнение", не engineering decision.

> [!question] 6. Интервьюер: "Ты написал ADR Iceberg. Защищай 60 секунд."

> [!success]- Ответ
> Структура:
> - **Context** (15s): "у нас F7 GDPR DELETE, F6 schema evolution friendly, team знает Spark+SQL (C7)".
> - **Decision** (10s): "Iceberg как table format для silver/gold zone".
> - **Why not alternatives** (15s): "Delta — vendor-lock на Databricks; Parquet — нет MERGE/DELETE".
> - **Trade-off accept** (10s): "Higher op complexity для compaction/snapshot retention, готовы инвестировать".
> - **Trigger** (10s): "Если перейдём на Databricks runtime — revisit".
