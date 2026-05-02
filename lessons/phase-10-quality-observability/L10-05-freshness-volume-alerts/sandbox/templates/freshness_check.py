"""L10-05 — freshness_check.py: запускается из Airflow PythonOperator.

Считывает результат health.sql, мапит severity → канал, шлёт alert
если хоть одна таблица != OK.

Usage в DAG:
    from freshness_check import run_freshness_check
    PythonOperator(task_id="freshness", python_callable=run_freshness_check)
"""

from __future__ import annotations

import json
import os
import sys
from typing import Any

import psycopg2
import requests

DB_DSN = os.environ["DB_DSN"]
SLACK_WEBHOOK_URL = os.environ.get("SLACK_WEBHOOK_URL", "")
PAGERDUTY_ROUTING_KEY = os.environ.get("PAGERDUTY_ROUTING_KEY", "")

CHANNEL_BY_SEVERITY = {
    "P0": "pagerduty",
    "P1": "pagerduty",
    "P2": "slack",
    "P3": "slack-digest",
}


def fetch_breaches() -> list[dict[str, Any]]:
    sql = """
        SELECT table_name, last_event_time, minutes_stale, severity
        FROM data_quality.freshness_history
        WHERE checked_at = (SELECT MAX(checked_at) FROM data_quality.freshness_history)
          AND severity != 'OK'
        ORDER BY severity;
    """
    with psycopg2.connect(DB_DSN) as conn, conn.cursor() as cur:
        cur.execute(sql)
        rows = cur.fetchall()
    return [
        {
            "table": r[0],
            "last_event": r[1].isoformat() if r[1] else None,
            "minutes_stale": float(r[2]) if r[2] else None,
            "severity": r[3],
        }
        for r in rows
    ]


def group_by_severity(
    breaches: list[dict[str, Any]],
) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for b in breaches:
        grouped.setdefault(b["severity"], []).append(b)
    return grouped


def send_slack(grouped: dict[str, list[dict[str, Any]]]) -> None:
    if not SLACK_WEBHOOK_URL:
        return
    blocks = []
    for sev, rows in grouped.items():
        if CHANNEL_BY_SEVERITY.get(sev) != "slack":
            continue
        lines = [
            f"• `{r['table']}` stale {r['minutes_stale']:.0f} min (last: {r['last_event']})"
            for r in rows
        ]
        blocks.append(
            {
                "type": "section",
                "text": {"type": "mrkdwn", "text": f"*{sev}*: {len(rows)} stale tables\n" + "\n".join(lines)},
            }
        )
    if blocks:
        requests.post(SLACK_WEBHOOK_URL, json={"blocks": blocks}, timeout=10)


def send_pagerduty(grouped: dict[str, list[dict[str, Any]]]) -> None:
    if not PAGERDUTY_ROUTING_KEY:
        return
    for sev in ("P0", "P1"):
        rows = grouped.get(sev, [])
        if not rows:
            continue
        # Один incident на severity-группу (grouping rule)
        payload = {
            "routing_key": PAGERDUTY_ROUTING_KEY,
            "event_action": "trigger",
            "dedup_key": f"freshness-{sev}",
            "payload": {
                "summary": f"{sev}: {len(rows)} tables stale",
                "severity": "critical" if sev == "P0" else "error",
                "source": "data-quality-monitor",
                "custom_details": {"tables": rows},
            },
        }
        requests.post(
            "https://events.pagerduty.com/v2/enqueue", json=payload, timeout=10
        )


def run_freshness_check() -> None:
    breaches = fetch_breaches()
    if not breaches:
        print("All tables OK.")
        return

    grouped = group_by_severity(breaches)
    print(json.dumps(grouped, indent=2, default=str))

    send_slack(grouped)
    send_pagerduty(grouped)

    # P0 — fail task, чтобы триггернуть retries/upstream-эффект
    if "P0" in grouped:
        print(f"P0 breach: {grouped['P0']}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    run_freshness_check()
