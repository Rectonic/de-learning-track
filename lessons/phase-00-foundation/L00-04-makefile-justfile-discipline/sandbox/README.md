# Sandbox — L00-04

В этом sandbox нет docker. Только эталонные `Makefile` и `justfile`, которые ты копируешь в `retail-360-data-platform`.

## Что внутри

- `templates/Makefile` — корневой, со всем каноническим набором targets и self-documenting help.
- `templates/justfile` — переведённый эквивалент.
- `exercises/01-add-target.md` — добавь свой target и протестируй идемпотентность.
- `exercises/02-translate-script.md` — перенеси README-команды реального репо в Makefile.

## Как использовать

```bash
cp templates/Makefile ~/projects/retail-360-data-platform/Makefile
cd ~/projects/retail-360-data-platform
make help
```
