---
lesson_code: L02-08
phase: 2
order: 8
title: CLI с typer
duration_hours: 1.5
prerequisites: [L02-03]
project: P2
artifacts: [retail360 CLI, ingest/transform/run subcommands]
tags: [python, cli, typer, click, ux]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Pipeline без CLI — это набор кусков кода, которые знает только автор. CLI — это контракт: команда + флаги + help. Через него pipeline запускают cron, Airflow, GitHub Actions, и сам автор через 6 месяцев. **typer** даёт type-driven CLI почти бесплатно: type hints → флаги, docstring → help, exit codes → exit codes.

## Outcomes
- Создаёшь typer app с подкомандами (`retail360 ingest orders --since=...`).
- Используешь type hints для автоматической валидации флагов (int, datetime, Path).
- Возвращаешь правильные exit codes (0 success, !=0 fail).
- Подключаешь `--verbose/-v` к logging level.
- Тестируешь CLI через `CliRunner`.

## Prerequisites
- [[L02-03-api-client-pagination-retries|L02-03]].

## Map к каркасу
- [[01_COURSE_MAP]] Phase 2.

## Концепт

> [!abstract] Mental model
> CLI — это публичный API твоего pipeline. Каждый `--flag` — это **commitment**: убрать его потом — breaking change для cron-jobs и DAG-ов. Поэтому: думай о флагах как об API, документируй, не хардкодь скрытое поведение, давай `--dry-run` для опасных операций.

### typer vs click vs argparse

- **argparse** — stdlib, многословный, для скриптов на 100 строк ок, но не для pipeline-tooling.
- **click** — декораторы, годами проверен, базис для typer.
- **typer** — поверх click, использует type hints. **Рекомендованный default для DE.**

### Anatomy of typer app

```python
import typer

app = typer.Typer(no_args_is_help=True)
ingest_app = typer.Typer()
app.add_typer(ingest_app, name="ingest")

@ingest_app.command("orders")
def ingest_orders(
    since: datetime = typer.Option(..., "--since", help="ISO datetime"),
    limit: int = typer.Option(1000, "--limit"),
    dry_run: bool = typer.Option(False, "--dry-run"),
) -> None:
    """Ingest orders since given datetime."""
    ...
```

### Exit codes

- `0` — success.
- `1` — generic failure.
- `2` — usage error (typer обрабатывает сам).
- `>=3` — domain-specific (например, `5` — quarantine threshold exceeded).

`raise typer.Exit(code=5)` — правильный способ выйти с кодом.

### --dry-run pattern

Для команд, которые что-то меняют (записывают, отправляют, создают): `--dry-run` логирует, что было бы сделано, но не делает. Сохраняет ночные дежурства.

## Шаги
1. `templates/cli.py` — typer app с двумя subcommands.
2. `templates/test_cli.py` — `CliRunner.invoke(app, [...])` + проверка exit code и stdout.
3. Запусти `python -m retail360 --help` и `python -m retail360 ingest orders --help`.

## Interactive scenario

> [!warning] Scenario
> Cron вызывает `retail360 ingest orders --since="$(date -d yesterday)"`. Однажды ночью cron упал, Airflow перезапустил. Через час позвонил аналитик: «orders за вчера дублированы». Что в CLI стоило сделать?

> [!success]- Разбор
> Команда не была идемпотентной — повторный запуск дописал. Решение на уровне CLI: (1) `--idempotency-key` обязательный или auto-derived из `since`+`until`; (2) под капотом — manifest pattern из L02-02 (skip если status=success); (3) добавить `--force` для override. Bonus: `--dry-run` показал бы что собирается записывать.

## AI prompts

> [!example] CLI scaffolding
> «У меня есть функция `ingest_orders(since, until, limit, dry_run)`. Сгенерируй typer-команду с правильными типами для каждого параметра, help-текстом и exit codes (5 = quarantine threshold exceeded, 6 = config error).»

## Quiz
[[L02-08-cli-typer/quiz|Quiz: 6 вопросов]]

## Anki
[[L02-08-cli-typer/anki.csv|anki.csv]]

## External repos
[[L02-08-cli-typer/external-repos|external-repos.md]]

## Project artifact
В `retail-360-data-platform/src/retail360/cli/`: `app.py` (root typer), `ingest.py`, `transform.py`. Console-entry point в `pyproject.toml`: `retail360 = "retail360.cli.app:app"`.

## Exit criteria
- [ ] `retail360 --help` показывает все команды.
- [ ] `retail360 ingest orders --help` показывает все флаги с типами.
- [ ] `--dry-run` для destructive команд.
- [ ] `--verbose/-v` меняет log level.
- [ ] CliRunner тесты для каждой команды.

## Spaced repetition
- D1: разница argparse/click/typer.
- D7: --dry-run флаг.
- D30: на ревью — exit code != 0?
