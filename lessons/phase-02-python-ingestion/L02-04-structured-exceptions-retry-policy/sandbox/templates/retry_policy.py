"""Reusable retry policy. Один объект — много функций."""

from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import TypeVar

from tenacity import (
    Retrying,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential_jitter,
)

from .exceptions import TransientError

logger = logging.getLogger(__name__)

T = TypeVar("T")


@dataclass(frozen=True)
class RetryPolicy:
    max_attempts: int = 5
    initial_wait_s: float = 1.0
    max_wait_s: float = 30.0
    jitter_s: float = 2.0
    retry_on: tuple[type[Exception], ...] = field(default=(TransientError,))

    def apply(self, func: Callable[..., T]) -> Callable[..., T]:
        """Decorator-style application."""
        from tenacity import retry as tenacity_retry

        return tenacity_retry(
            retry=retry_if_exception_type(self.retry_on),
            stop=stop_after_attempt(self.max_attempts),
            wait=wait_exponential_jitter(
                initial=self.initial_wait_s,
                max=self.max_wait_s,
                jitter=self.jitter_s,
            ),
            reraise=True,
        )(func)

    def iterator(self) -> Retrying:
        """For-loop style. Use: `for attempt in policy.iterator(): with attempt: ...`"""
        return Retrying(
            retry=retry_if_exception_type(self.retry_on),
            stop=stop_after_attempt(self.max_attempts),
            wait=wait_exponential_jitter(
                initial=self.initial_wait_s,
                max=self.max_wait_s,
                jitter=self.jitter_s,
            ),
            reraise=True,
        )


DEFAULT_POLICY = RetryPolicy()
