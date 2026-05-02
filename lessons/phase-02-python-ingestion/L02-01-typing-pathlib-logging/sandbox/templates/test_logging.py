"""Smoke-test для setup_logging — проверяет что dictConfig правильно отрабатывает."""

from __future__ import annotations

import logging

from logging_setup import setup_logging


def test_setup_logging_sets_root_level(capsys) -> None:
    setup_logging("INFO")
    logger = logging.getLogger("test")
    logger.info("hello")
    captured = capsys.readouterr()
    assert "hello" in captured.out
    assert "INFO" in captured.out


def test_setup_logging_filters_below_level(capsys) -> None:
    setup_logging("WARNING")
    logger = logging.getLogger("test")
    logger.info("invisible")
    logger.warning("visible")
    captured = capsys.readouterr()
    assert "invisible" not in captured.out
    assert "visible" in captured.out
