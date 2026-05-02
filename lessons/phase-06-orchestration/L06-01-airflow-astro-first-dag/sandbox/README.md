# Sandbox — L06-01

## Старт

```bash
brew install astro                 # macOS, либо см. astronomer.io/docs
mkdir -p orchestration && cd orchestration
astro dev init
cp ../templates/retail360_daily.py dags/retail360_daily.py
astro dev start                    # webserver: http://localhost:8080  (admin/admin)
```

## Acceptance

- [ ] DAG `retail360_daily` виден в UI и включён.
- [ ] Manual trigger проходит зелёным (или fail на отсутствии CLI — это ожидаемо без полной инфры).
- [ ] Видишь Graph / Gantt / Logs в UI.
- [ ] Gracefully останавливаешь: `astro dev stop && astro dev kill`.

## Tear down

```bash
astro dev kill           # удаляет контейнеры и тома
docker volume prune -f   # подчищает orphans
```
