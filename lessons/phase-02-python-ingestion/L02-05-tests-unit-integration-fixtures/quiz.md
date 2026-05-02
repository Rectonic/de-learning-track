# Quiz — L02-05 Tests

> Confidence до: __ / 5

> [!question] 1. tmp_path vs хардкод `/tmp/test/`?
> [!success]- Ответ
> `tmp_path` — built-in pytest fixture, уникальная папка на тест, авто-cleanup. Хардкод — race conditions между тестами, остатки от прошлых прогонов, fluky тесты.

> [!question] 2. Зачем conftest.py?
> [!success]- Ответ
> Файл с фикстурами, доступными всем тестам в этой папке и поддиректориях. Без conftest нужно импортировать фикстуры в каждый файл — DRY ломается.

> [!question] 3. Scope фикстуры — function vs session?
> [!success]- Ответ
> function (default) — новая на каждый тест, безопасно, изолированно. session — одна на весь run, только для дорогих setup (testcontainer, database connection).

> [!question] 4. Когда `monkeypatch.setenv` вместо `os.environ[...]`?
> [!success]- Ответ
> Всегда. monkeypatch автоматически откатывает env после теста. Прямая запись в os.environ остаётся между тестами и ломает изоляцию.

> [!question] 5. Unit vs integration test — критерий разделения?
> [!success]- Ответ
> Unit: не открывает port, не ходит на диск (или только tmp_path), миллисекунды. Integration: трогает реальный Postgres/MinIO/Kafka через docker compose. E2E: full pipeline.

> [!question] 6. `parametrize` vs цикл `for case in cases:`?
> [!success]- Ответ
> Parametrize: каждый case — отдельный тест в отчёте, fail виден точечно (`test_x[case_3]`). Цикл: первый fail прерывает остальные, в отчёте один тест.

> [!question] 7. VCR cassettes — когда полезны?
> [!success]- Ответ
> Integration tests против внешних API. Первый прогон делает реальный вызов, записывает YAML, дальше replay без сети. Чисть PII перед коммитом.

> [!question] 8. `pytest.mark.slow` — зачем?
> [!success]- Ответ
> Маркер для медленных тестов. В default `addopts = "-m 'not slow'"`. Локально и в fast CI — быстрый набор; в nightly — `pytest -m slow` гонит полный.

> Confidence после: __ / 5
