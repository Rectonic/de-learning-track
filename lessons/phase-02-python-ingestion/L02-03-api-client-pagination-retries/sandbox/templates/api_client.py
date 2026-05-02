"""Production-grade API client. Шаблон, переиспользуй для каждого источника."""

from __future__ import annotations

import logging
from typing import Any

import httpx
from tenacity import (
    RetryCallState,
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential_jitter,
)

logger = logging.getLogger(__name__)


class TransientError(Exception):
    """Wrap retry-able errors so tenacity sees a single type."""


class PermanentError(Exception):
    """4xx and other non-retryable errors."""


def _classify(response: httpx.Response) -> None:
    """Raise TransientError for retryable, PermanentError for not."""
    code = response.status_code
    if 200 <= code < 300:
        return
    if code == 429 or 500 <= code < 600:
        retry_after = response.headers.get("Retry-After")
        msg = f"transient {code} (Retry-After={retry_after})"
        raise TransientError(msg)
    raise PermanentError(f"permanent {code}: {response.text[:200]}")


def _log_retry(state: RetryCallState) -> None:
    if state.outcome and state.outcome.failed:
        logger.warning(
            "retry attempt=%d after=%.2fs error=%r",
            state.attempt_number,
            state.next_action.sleep if state.next_action else 0.0,
            state.outcome.exception(),
        )


class APIClient:
    def __init__(
        self,
        *,
        base_url: str,
        api_key: str,
        timeout: tuple[float, float] = (5.0, 30.0),
    ) -> None:
        self._client = httpx.Client(
            base_url=base_url,
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=httpx.Timeout(connect=timeout[0], read=timeout[1], write=timeout[1], pool=timeout[1]),
        )
        self._base_url = base_url

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> "APIClient":
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    @retry(
        retry=retry_if_exception_type((TransientError, httpx.TransportError, httpx.TimeoutException)),
        stop=stop_after_attempt(5),
        wait=wait_exponential_jitter(initial=1, max=30, jitter=2),
        before_sleep=_log_retry,
        reraise=True,
    )
    def get(self, path: str, *, params: dict[str, Any] | None = None) -> dict[str, Any]:
        safe_params = {k: ("***" if k in {"api_key", "token"} else v) for k, v in (params or {}).items()}
        logger.info("GET %s%s params=%s", self._base_url, path, safe_params)
        response = self._client.get(path, params=params)
        _classify(response)
        return response.json()
