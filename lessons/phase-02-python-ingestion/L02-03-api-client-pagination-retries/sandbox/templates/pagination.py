"""Generator-based pagination. Не загружай всё в память."""

from __future__ import annotations

import logging
from collections.abc import Iterator
from typing import Any

from .api_client import APIClient

logger = logging.getLogger(__name__)


def paginate_cursor(
    client: APIClient,
    path: str,
    *,
    params: dict[str, Any] | None = None,
    data_key: str = "data",
    cursor_key: str = "next_cursor",
    page_size: int = 100,
    max_pages: int | None = None,
) -> Iterator[dict[str, Any]]:
    """Yield records by following cursor until exhausted.

    Работает одинаково на 100 и 100M записей: память O(page_size).
    """
    query = dict(params or {})
    query.setdefault("limit", page_size)
    cursor: str | None = None
    page_no = 0

    while True:
        if cursor is not None:
            query["cursor"] = cursor
        response = client.get(path, params=query)
        page_no += 1
        rows = response.get(data_key, [])
        logger.info("page=%d rows=%d", page_no, len(rows))
        yield from rows

        cursor = response.get(cursor_key)
        if not cursor:
            return
        if max_pages is not None and page_no >= max_pages:
            logger.warning("max_pages=%d reached, stopping", max_pages)
            return


def paginate_offset(
    client: APIClient,
    path: str,
    *,
    params: dict[str, Any] | None = None,
    data_key: str = "data",
    page_size: int = 100,
    max_pages: int | None = None,
) -> Iterator[dict[str, Any]]:
    """Offset-based pagination (offset/limit).

    Опаснее cursor: на изменяющихся данных может пропустить или дублировать строки.
    Используй только если API не поддерживает cursor.
    """
    query = dict(params or {})
    query["limit"] = page_size
    offset = 0
    page_no = 0

    while True:
        query["offset"] = offset
        response = client.get(path, params=query)
        page_no += 1
        rows = response.get(data_key, [])
        logger.info("page=%d offset=%d rows=%d", page_no, offset, len(rows))
        if not rows:
            return
        yield from rows

        if len(rows) < page_size:
            return
        offset += page_size
        if max_pages is not None and page_no >= max_pages:
            logger.warning("max_pages=%d reached, stopping", max_pages)
            return
