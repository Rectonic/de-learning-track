# Sandbox — L07-04

```bash
python templates/skew_demo.py 2>&1 | tee skew-output.log
```

В Spark UI пока процесс жив:
- Stage Detail для join → проверь Task Duration min/max.
- AQE skew detected → видишь split partition.

Эксперимент:
- Запусти с `skew_aqe=False` (поправь в коде) → max task в 5-10× больше median.
- Запусти с `skew_aqe=True` → AQE split → max task ближе к median.

## Acceptance

- [ ] Видишь skew в UI numerically (max vs median).
- [ ] AQE skew handling даёт измеримое улучшение.
- [ ] Заполнен `spark-skew-case-study.md` с реальными числами.
