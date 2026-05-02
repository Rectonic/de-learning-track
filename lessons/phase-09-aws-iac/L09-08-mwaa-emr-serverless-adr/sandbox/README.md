# Sandbox — L09-08

Этот урок — **bookwork** (system design без кода). Артефакты — два ADR.

## Steps

1. Прочитай `templates/adr-0013-orchestration.md` и `templates/adr-0014-batch-compute.md`.
2. Скопируй их в `adr/` твоего проекта retail-360-data-platform.
3. **Адаптируй под себя:** замени Astronomer Cloud / EMR Serverless если у тебя другой контекст (e.g. corporate VPC = MWAA).
4. Каждый ADR должен содержать: Status, Context, Decision, Consequences, Alternatives rejected, Trigger to revisit, Verification.

## Self-check

Открой ADR-0013 и проверь:

- [ ] Decision сформулирован одним предложением.
- [ ] Минимум 3 alternatives rejected с РАЗНЫМИ reasons.
- [ ] Trigger to revisit — это конкретные численные условия (не «когда понадобится»).
- [ ] Cost estimate содержит реальные цифры для твоего объёма.

То же для ADR-0014.

## Practice prompt

Напиши **третий** ADR (`adr/0015-streaming-compute.md`) для решения «Kafka на EC2 vs MSK Serverless vs Confluent Cloud free tier». Используй те же критерии: cost, ops, lock-in, latency, lock-in.

## Acceptance

- [ ] ADR-0013 (orchestration) написан и адаптирован.
- [ ] ADR-0014 (batch compute) написан и адаптирован.
- [ ] (Bonus) ADR-0015 (streaming) написан самостоятельно.
- [ ] Все ADR имеют trigger to revisit (срок или метрика).
- [ ] Можешь за 30 секунд защитить любое решение перед manager-figure.
