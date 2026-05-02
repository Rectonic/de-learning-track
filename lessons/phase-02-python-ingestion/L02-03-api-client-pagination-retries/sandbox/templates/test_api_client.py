"""Tests для api_client с respx (mock httpx).

Run: pytest -v test_api_client.py
"""

from __future__ import annotations

import httpx
import pytest
import respx

from .api_client import APIClient, PermanentError, TransientError


@pytest.fixture
def client() -> APIClient:
    c = APIClient(base_url="https://api.example.com", api_key="test-key", timeout=(1.0, 2.0))
    yield c
    c.close()


@respx.mock
def test_get_success(client: APIClient) -> None:
    respx.get("https://api.example.com/orders").respond(200, json={"data": [{"id": 1}]})
    result = client.get("/orders")
    assert result == {"data": [{"id": 1}]}


@respx.mock
def test_4xx_no_retry(client: APIClient) -> None:
    """4xx — твой баг, retry не помогает."""
    route = respx.get("https://api.example.com/missing").respond(404, text="not found")
    with pytest.raises(PermanentError):
        client.get("/missing")
    assert route.call_count == 1


@respx.mock
def test_5xx_retries_then_succeeds(client: APIClient) -> None:
    route = respx.get("https://api.example.com/orders")
    route.side_effect = [
        httpx.Response(503, text="degraded"),
        httpx.Response(503, text="degraded"),
        httpx.Response(200, json={"data": []}),
    ]
    result = client.get("/orders")
    assert result == {"data": []}
    assert route.call_count == 3


@respx.mock
def test_5xx_exhausts_retries(client: APIClient) -> None:
    respx.get("https://api.example.com/orders").respond(500, text="oops")
    with pytest.raises(TransientError):
        client.get("/orders")


@respx.mock
def test_429_with_retry_after(client: APIClient) -> None:
    """429 — TransientError с Retry-After header."""
    route = respx.get("https://api.example.com/orders")
    route.side_effect = [
        httpx.Response(429, headers={"Retry-After": "1"}, text="slow down"),
        httpx.Response(200, json={"data": [{"id": 7}]}),
    ]
    result = client.get("/orders")
    assert result["data"] == [{"id": 7}]
    assert route.call_count == 2


@respx.mock
def test_secrets_redacted_in_logs(client: APIClient, caplog: pytest.LogCaptureFixture) -> None:
    respx.get("https://api.example.com/orders").respond(200, json={"data": []})
    with caplog.at_level("INFO"):
        client.get("/orders", params={"api_key": "leaked", "limit": 10})
    log_output = "\n".join(r.message for r in caplog.records)
    assert "leaked" not in log_output
    assert "***" in log_output
