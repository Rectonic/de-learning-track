# Sandbox — L05-09 dbt slim CI

Целевой workflow: `templates/dbt-ci.yml` запускает `sqlfluff lint` и `dbt build` только для изменённых моделей через `state:modified+ --defer --state ./prod-manifest`.

## Идея

Slim CI = pre-merge проверка, которая компилирует и тестирует **только то, что изменилось** в PR (плюс downstream через `+`), используя `manifest.json` от последнего успешного prod-run как baseline. Не изменённые модели берутся из prod (defer), благодаря чему CI не пересоздаёт всё хранилище.

```
[PR opened] → [checkout] → [download prod-manifest artifact]
                                ↓
                          [dbt build --select state:modified+ --defer --state ./prod-manifest]
                                ↓
                          [pass / fail]
```

## Локально воспроизвести защиту

```bash
mkdir -p prod-manifest
cp ./target/manifest.json prod-manifest/manifest.json   # после успешного prod-run

# меняем модель fct_orders
dbt build \
  --select state:modified+ state:modified.macros+ \
  --defer \
  --state ./prod-manifest \
  --fail-fast
```

## Workflow в репо

Скопируй `templates/dbt-ci.yml` в `.github/workflows/dbt-ci.yml` своего dbt-репо. Дополнительно нужен второй workflow на `push: main` (`dbt-prod.yml`) — он билдит prod, а в конце делает `actions/upload-artifact@v4 with name: prod-manifest, path: ./target/manifest.json`. CI на PR качает этот artifact.

## Минимальный prod uploader (фрагмент)

```yaml
- name: Upload prod manifest
  if: success()
  uses: actions/upload-artifact@v4
  with:
    name: prod-manifest
    path: target/manifest.json
    retention-days: 14
```

## Проверка

1. Открой PR с изменением одной staging-модели → CI должен билдить только её и downstream marts.
2. Открой PR с изменением макроса → CI должен переcобрать всё, что использует макрос (`state:modified.macros+`).
3. Удали artifact prod-manifest вручную → CI пойдёт по ветке "No baseline manifest" и сделает full build (медленно, но не падает).
