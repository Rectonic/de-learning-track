"""CliRunner тесты для retail360 CLI."""

from __future__ import annotations

from typer.testing import CliRunner

from .cli import app

runner = CliRunner()


def test_version() -> None:
    result = runner.invoke(app, ["version"])
    assert result.exit_code == 0
    assert "0.1.0" in result.stdout


def test_help_shows_subcommands() -> None:
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "ingest" in result.stdout
    assert "transform" in result.stdout


def test_ingest_orders_dry_run() -> None:
    result = runner.invoke(
        app, ["ingest", "orders", "--since=2026-04-28T00:00:00", "--dry-run"]
    )
    assert result.exit_code == 0
    assert "[dry-run]" in result.stdout


def test_ingest_orders_missing_required() -> None:
    result = runner.invoke(app, ["ingest", "orders"])
    assert result.exit_code == 2  # typer usage error


def test_transform_run() -> None:
    result = runner.invoke(app, ["transform", "run", "fct_orders", "--full-refresh"])
    assert result.exit_code == 0
    assert "fct_orders" in result.stdout
    assert "full_refresh=True" in result.stdout


def test_invalid_limit() -> None:
    result = runner.invoke(
        app, ["ingest", "orders", "--since=2026-04-28T00:00:00", "--limit=0"]
    )
    assert result.exit_code != 0
