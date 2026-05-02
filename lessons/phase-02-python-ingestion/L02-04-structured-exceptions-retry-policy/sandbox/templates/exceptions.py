"""Иерархия exceptions для Retail 360 ingestion."""

from __future__ import annotations


class Retail360Error(Exception):
    """Base. Никогда не raise напрямую — используй subclass."""


class TransientError(Retail360Error):
    """Retry помогает: 5xx, network blip, lock timeout."""


class APIError5xx(TransientError):
    def __init__(self, status: int, url: str, body_excerpt: str = "") -> None:
        self.status = status
        self.url = url
        self.body_excerpt = body_excerpt
        super().__init__(f"API {status} at {url}: {body_excerpt[:200]}")


class NetworkError(TransientError):
    """Connection refused, DNS failure, timeout."""


class DBLockTimeout(TransientError):
    """Lock wait timeout — retry с backoff."""


class PermanentError(Retail360Error):
    """Retry не помогает: 4xx, schema, contract."""


class APIError4xx(PermanentError):
    def __init__(self, status: int, url: str, body_excerpt: str = "") -> None:
        self.status = status
        self.url = url
        self.body_excerpt = body_excerpt
        super().__init__(f"API {status} at {url}: {body_excerpt[:200]}")


class DataValidationError(PermanentError):
    """Row не прошёл schema. Quarantine, не retry."""

    def __init__(self, message: str, *, row: dict[str, object] | None = None) -> None:
        self.row = row
        super().__init__(message)


class ContractViolation(PermanentError):
    """Downstream contract сломан — alert."""


class ConfigError(Retail360Error):
    """Missing/invalid config. Raise при старте, до первого вызова."""


class BudgetExceeded(Retail360Error):
    """Retry budget исчерпан — bail out."""
