# Sandbox — L06-02

```bash
cp templates/taskflow_example.py orchestration/dags/
astro dev start
# UI → trigger taskflow_example → Graph view + Mapped Tasks
```

## Acceptance

- [ ] DAG `taskflow_example` отрабатывает зелёным.
- [ ] В Graph: 3 узла (`list_hour_partitions` → `process_partition` → `aggregate`); средний — mapped (видно "[24]" или индексы).
- [ ] Кликни на mapped task → "Mapped Tasks" tab → 24 instance'а.
