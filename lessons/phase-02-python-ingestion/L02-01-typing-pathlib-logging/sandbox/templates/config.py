"""Settings — единая точка чтения env vars. Иммутабельна, type-checked."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    data_root: Path
    log_level: str
    api_key: str
    api_base_url: str

    @classmethod
    def from_env(cls) -> "Settings":
        try:
            api_key = os.environ["RETAIL360_API_KEY"]
        except KeyError as e:
            raise RuntimeError(
                "RETAIL360_API_KEY env var is required. "
                "Set it via .env or export. See .env.example."
            ) from e

        return cls(
            data_root=Path(os.environ.get("RETAIL360_DATA_ROOT", "./data")),
            log_level=os.environ.get("RETAIL360_LOG_LEVEL", "INFO"),
            api_key=api_key,
            api_base_url=os.environ.get(
                "RETAIL360_API_BASE_URL", "https://api.retail360.example/v1"
            ),
        )
