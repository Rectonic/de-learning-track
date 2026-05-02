"""Тесты иерархии и retry policy."""

from __future__ import annotations

import pytest

from .exceptions import (
    APIError4xx,
    APIError5xx,
    PermanentError,
    Retail360Error,
    TransientError,
)
from .retry_policy import RetryPolicy


def test_hierarchy_isa() -> None:
    assert issubclass(TransientError, Retail360Error)
    assert issubclass(PermanentError, Retail360Error)
    assert issubclass(APIError5xx, TransientError)
    assert issubclass(APIError4xx, PermanentError)


def test_chain_preserves_traceback() -> None:
    try:
        try:
            raise ValueError("original")
        except ValueError as e:
            raise APIError5xx(503, "/orders", "boom") from e
    except APIError5xx as final:
        assert final.__cause__ is not None
        assert isinstance(final.__cause__, ValueError)


def test_policy_retries_transient() -> None:
    calls = {"n": 0}
    policy = RetryPolicy(max_attempts=3, initial_wait_s=0.0, max_wait_s=0.0, jitter_s=0.0)

    @policy.apply
    def flaky() -> str:
        calls["n"] += 1
        if calls["n"] < 3:
            raise APIError5xx(503, "/x")
        return "ok"

    assert flaky() == "ok"
    assert calls["n"] == 3


def test_policy_does_not_retry_permanent() -> None:
    calls = {"n": 0}
    policy = RetryPolicy(max_attempts=5, initial_wait_s=0.0, max_wait_s=0.0, jitter_s=0.0)

    @policy.apply
    def bad_request() -> None:
        calls["n"] += 1
        raise APIError4xx(400, "/x", "bad payload")

    with pytest.raises(APIError4xx):
        bad_request()
    assert calls["n"] == 1
