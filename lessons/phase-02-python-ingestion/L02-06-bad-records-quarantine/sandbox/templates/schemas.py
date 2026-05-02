"""Pydantic v2 schemas для Retail 360 ingestion."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class OrderRow(BaseModel):
    order_id: str = Field(min_length=1, max_length=64)
    customer_id: str = Field(min_length=1, max_length=64)
    store_id: str = Field(min_length=1, max_length=32)
    amount_cents: int = Field(ge=0, le=10_000_000_00)
    currency: Literal["USD", "EUR", "GBP", "JPY"]
    status: Literal["pending", "paid", "cancelled", "refunded"]
    ordered_at: datetime
    paid_at: datetime | None = None


class CustomerRow(BaseModel):
    customer_id: str = Field(min_length=1, max_length=64)
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    full_name: str = Field(min_length=1, max_length=200)
    country: str = Field(min_length=2, max_length=2)
    created_at: datetime
