"""Локальный stub. В прод-репо использовать общий retail360.errors."""

from __future__ import annotations


class BudgetExceeded(Exception):
    """Validation rate превысил abort threshold."""
