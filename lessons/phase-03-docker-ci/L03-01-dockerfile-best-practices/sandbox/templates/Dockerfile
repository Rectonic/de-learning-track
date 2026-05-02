# syntax=docker/dockerfile:1.7
# Multi-stage build: builder + slim runtime.

# ---------- Stage 1: builder ----------
FROM python:3.12.5-slim-bookworm AS builder

WORKDIR /build

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml ./
COPY requirements.txt ./

RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --no-cache-dir --target=/install -r requirements.txt

# ---------- Stage 2: runtime ----------
FROM python:3.12.5-slim-bookworm AS runtime

LABEL org.opencontainers.image.source="https://github.com/your-org/retail-360-data-platform"
LABEL org.opencontainers.image.description="Retail 360 ingestion CLI"

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app/src

RUN useradd -u 1000 -m appuser

WORKDIR /app

COPY --from=builder /install /usr/local/lib/python3.12/site-packages
COPY src/ /app/src/
COPY README.md /app/

USER appuser

ENTRYPOINT ["python", "-m", "retail360.cli.app"]
CMD ["--help"]
