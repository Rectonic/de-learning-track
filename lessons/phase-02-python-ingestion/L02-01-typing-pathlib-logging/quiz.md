# Quiz — L02-01 typing, pathlib, logging

> Confidence до: __ / 5

> [!question] 1. Зачем type hints в Python, если он dynamic?
> [!success]- Ответ
> Они описывают контракт функции явно, IDE/mypy ловят class ошибок до прогона (передал dict вместо list, забыл None case). В DE-коде где данные текут между модулями, типы — самый дешёвый защитник интерфейсов.

> [!question] 2. Почему `pathlib.Path` лучше строк?
> [!success]- Ответ
> Cross-platform separators, методы (.exists, .parent, .with_suffix, .glob), нет ошибок string concatenation на Windows. Никаких `os.path.join`. Если у тебя путь — он `Path`, не `str`.

> [!question] 3. Когда print, когда logger.info, когда raise?
> [!success]- Ответ
> `print` — только CLI-output для пользователя (`__main__`). `logger.info` — operational events (start, finish, count). `logger.warning` — recoverable surprises. `logger.error` — failure, нужен investigation. `raise` — failure, останавливаем.

> [!question] 4. Зачем Settings dataclass с from_env?
> [!success]- Ответ
> Единая точка чтения env vars; типы; `frozen=True` = immutable; fail-fast при отсутствии required переменной (`os.environ['X']` бросит KeyError на старте, а не через час pipeline). Никакого `os.environ.get('X')` россыпью по коду.

> [!question] 5. Почему `collections.abc.Iterable` вместо `list`?
> [!success]- Ответ
> Контракт «нужен iterable» шире — функция примет list, tuple, generator, set. Если ты типизируешь как `list`, ты заставляешь caller материализовать данные в память даже если функция читает потоково.

> [!question] 6. Что такое `disable_existing_loggers: False` в dictConfig?
> [!success]- Ответ
> Без этого флага все логгеры сторонних библиотек (requests, sqlalchemy) выключаются на момент `dictConfig`. С `False` — они продолжают работать, наследуя root config. Почти всегда хочешь `False`.

> [!question] 7. Чем `X | None` лучше `Optional[X]`?
> [!success]- Ответ
> Python 3.10+ syntax, читается как «X или None» без import'а Optional, унифицировано с обычными union types. Optional остался для legacy.

> [!question] 8. Почему type hint `object` вместо `Any` для unknown JSON?
> [!success]- Ответ
> `Any` отключает type-check вообще; `object` сохраняет его — mypy потребует isinstance/cast перед операциями. `Any` — это «доверяю», `object` — это «не знаю, проверю».

> Confidence после: __ / 5
