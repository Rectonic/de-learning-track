# Sandbox — L07-05

```bash
python templates/coalesce_baseline.py
ls -lh /tmp/retail360-spark/coalesce-lab/*/
```

Сравнение:
- `default`: 32 файла (default shuffle.partitions).
- `coalesce-4`: 4 файла, но размер может быть неравномерным.
- `repartition-4`: 4 balanced файла (extra shuffle stage).
- `by-country`: 3 directory (US/DE/FR), по 1 файлу в каждой.

## Acceptance

- [ ] Числа файлов совпадают с ожиданиями.
- [ ] Понимаешь, как `repartition("country")` + `partitionBy("country")` работают вместе.
- [ ] Видишь, что без `repartition()` перед `partitionBy()` было бы 32 × 3 = 96 файлов.
