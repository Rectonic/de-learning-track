"""Centralized logging configuration. Call setup_logging() once at process startup."""

from __future__ import annotations

import logging
import logging.config
import sys


def setup_logging(level: str = "INFO") -> None:
    logging.config.dictConfig({
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "default": {
                "format": "%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
                "datefmt": "%Y-%m-%dT%H:%M:%S%z",
            },
        },
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "formatter": "default",
                "stream": sys.stdout,
            },
        },
        "root": {
            "level": level,
            "handlers": ["console"],
        },
        "loggers": {
            # Заглушаем шум из сторонних библиотек.
            "urllib3": {"level": "WARNING"},
            "botocore": {"level": "WARNING"},
        },
    })
