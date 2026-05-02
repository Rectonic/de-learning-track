# Sandbox — L06-08 Incident drill

```bash
cp templates/buggy_dag.py orchestration/dags/
astro dev start
```

## Drill: пройди 5 фаз protocol

1. UI → trigger `incident_drill` за `2026-04-28`. Task `transform` упадёт.
2. **Contain**: симулируй "pause downstream" mentально (или реально, если есть consumer DAG).
3. **Diagnose**: открой Logs `transform` → видишь `ZeroDivisionError`. Почему? `fetch` вернул 0.
4. **Mitigate**: edit `buggy_dag.py`, добавь:
   ```python
   if rowcount == 0:
       return {"avg": 0, "ds": ds, "warning": "empty source"}
   ```
5. **Recover**: UI → Clear failed `transform` → re-run.
6. **Postmortem**: заполни `postmortem-template.md` целиком, сохрани в `docs/postmortems/2026-04-28-incident-drill.md`.

## Acceptance

- [ ] Идентифицировал root cause без подсказок.
- [ ] Hot fix не сломал другие даты (idempotent).
- [ ] Заполненный postmortem с ≥3 action items.
- [ ] Понял, почему freshness check + guard на empty — оба нужны (defense in depth).
