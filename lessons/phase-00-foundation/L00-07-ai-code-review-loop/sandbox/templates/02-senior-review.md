# Prompt: Senior code review

Когда использовать: после каждого commit'a над чем-то новым.

```
Вот мой [Makefile / pyproject.toml / SQL / DAG / Dockerfile]:

[код в triple-backtick]

Контекст:
- Проект: [retail-360-data-platform / pet / production].
- Стадия: [POC / learning / pre-prod / prod].
- Stack: [Python 3.11 + uv + Postgres + DuckDB + ...].
- Что я хочу проверить: [идемпотентность / читаемость / безопасность / всё].

Проведи review с позиции senior data engineer.
Структура ответа:
- ✅ Что хорошо (production-привычки уже есть).
- ⚠️ Что критично (баги, безопасность, идемпотентность).
- 💡 Что nice-to-have (стиль, оптимизация).

Не хвали — это учебный код, мне нужен максимально жёсткий feedback.
Если есть очевидно неправильное — скажи прямо.
```

## Что записать в `docs/reviews/`

- Что AI назвал critical.
- Что я **уже знал**, но забыл применить → в Anki.
- Что было сюрпризом → в `80_Gap Log`.
