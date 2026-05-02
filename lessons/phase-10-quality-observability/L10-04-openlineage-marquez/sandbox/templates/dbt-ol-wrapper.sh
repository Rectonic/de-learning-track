#!/usr/bin/env bash
# L10-04 — dbt с OpenLineage emit в локальный Marquez.
# Usage: ./dbt-ol-wrapper.sh run --select fct_orders
#
# Перед запуском:
#   pip install openlineage-dbt
#   docker compose -f ../marquez-compose.yml up -d

set -euo pipefail

export OPENLINEAGE_URL="${OPENLINEAGE_URL:-http://localhost:5000}"
export OPENLINEAGE_NAMESPACE="${OPENLINEAGE_NAMESPACE:-retail360-dbt-dev}"

# dbt-ol парсит target/manifest.json + run_results.json после run и эмитит OL события
exec dbt-ol "$@"
