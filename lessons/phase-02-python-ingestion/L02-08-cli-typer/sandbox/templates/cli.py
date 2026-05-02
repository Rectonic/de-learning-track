"""retail360 CLI. Type hints → флаги, docstring → help."""

from __future__ import annotations

import logging
import sys
from datetime import datetime
from pathlib import Path

import typer

logger = logging.getLogger(__name__)

app = typer.Typer(no_args_is_help=True, add_completion=False, help="Retail 360 data platform CLI.")
ingest_app = typer.Typer(no_args_is_help=True, help="Ingest commands.")
transform_app = typer.Typer(no_args_is_help=True, help="Transform commands.")
app.add_typer(ingest_app, name="ingest")
app.add_typer(transform_app, name="transform")


def _setup_logging(verbose: int) -> None:
    level = {0: logging.WARNING, 1: logging.INFO}.get(verbose, logging.DEBUG)
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(name)s :: %(message)s")


@app.callback()
def root(
    verbose: int = typer.Option(
        0,
        "-v",
        "--verbose",
        count=True,
        help="Verbosity. -v=INFO, -vv=DEBUG.",
    ),
) -> None:
    _setup_logging(verbose)


@ingest_app.command("orders")
def ingest_orders(
    since: datetime = typer.Option(..., "--since", help="ISO datetime."),
    until: datetime | None = typer.Option(None, "--until"),
    limit: int = typer.Option(1000, "--limit", min=1, max=1_000_000),
    out_dir: Path = typer.Option(Path("./data/raw"), "--out-dir", file_okay=False),
    dry_run: bool = typer.Option(False, "--dry-run", help="Show what would be done."),
) -> None:
    """Ingest orders since given datetime."""
    logger.info("ingest orders since=%s until=%s limit=%d out=%s dry_run=%s", since, until, limit, out_dir, dry_run)
    if dry_run:
        typer.echo(f"[dry-run] would ingest orders since={since} → {out_dir}")
        raise typer.Exit(code=0)

    typer.echo(f"ingested {limit} orders since {since.isoformat()} → {out_dir}")


@transform_app.command("run")
def transform_run(
    model: str = typer.Argument(..., help="Model name, e.g. fct_orders."),
    full_refresh: bool = typer.Option(False, "--full-refresh"),
) -> None:
    """Run a transform."""
    logger.info("transform run model=%s full_refresh=%s", model, full_refresh)
    typer.echo(f"running model={model} full_refresh={full_refresh}")


@app.command("version")
def version() -> None:
    """Show version."""
    typer.echo("retail360 0.1.0")


if __name__ == "__main__":
    sys.exit(app())
