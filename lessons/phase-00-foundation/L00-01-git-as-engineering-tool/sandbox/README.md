# Sandbox — L00-01

## Что внутри

- `Makefile` с `init`, `rebase`, `bisect-demo`, `clean`.
- `scenarios/` — пошаговые сценарии для практики.
- `templates/gitignore` — стартовый `.gitignore`.
- `templates/adr-0001.md` — шаблон первого ADR.

## Как запустить

```bash
cd sandbox
make init     # создаёт ../../../../retail-360-data-platform/.git
make rebase   # сценарий с 5 разговорными коммитами и rebase -i
make bisect-demo
```

После этого работай в `retail-360-data-platform/` (он лежит **рядом** с vault, не внутри — чтобы не было репо-в-репо).

## Файлы

- `scenarios/01-atomic.md` — тренировка атомарных коммитов.
- `scenarios/02-rollback.md` — `git revert` под нагрузкой.
- `scenarios/03-bisect.md` — поиск виновника бага.
