# External repos — L02-01

## Type hints in production data code

1. **[python/typeshed](https://github.com/python/typeshed)** — stub'ы для stdlib и популярных пакетов. Полезно как референс «как типизировать сложные API».
2. **[pydantic/pydantic](https://github.com/pydantic/pydantic)** — runtime validation на основе type hints. После dataclass это следующий шаг для config / API contracts.

## Logging patterns

3. **[hynek/structlog](https://github.com/hynek/structlog)** — structured logging (JSON output, context binding). Production-grade alternative dictConfig.
4. **[python/cpython — Lib/logging](https://github.com/python/cpython/tree/main/Lib/logging)** — исходник stdlib logging. Читать config.py — там вся логика dictConfig.

## Reference codebases

5. **[apache/airflow — airflow/utils/log/](https://github.com/apache/airflow/tree/main/airflow/utils/log)** — production logging config от Airflow. Хороший пример как настраивать handlers для разных компонентов.

## Дополнительное чтение

- [Python typing docs](https://docs.python.org/3/library/typing.html) — главы про collections.abc, Protocol, TypedDict.
- [Real Python — pathlib tutorial](https://realpython.com/python-pathlib/).
- [PEP 585](https://peps.python.org/pep-0585/) — почему `list[int]` вместо `List[int]`.
