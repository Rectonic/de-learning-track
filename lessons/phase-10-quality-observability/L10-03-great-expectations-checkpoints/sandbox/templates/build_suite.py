"""L10-03 — build GX suite for orders.csv ingest validation.

Usage:
    pip install great-expectations==0.18.*
    python templates/build_suite.py
"""

from __future__ import annotations

from pathlib import Path

import great_expectations as gx


def main() -> None:
    context = gx.get_context(mode="file")

    # Datasource + asset
    datasource_name = "retail360-batches"
    if datasource_name not in [ds.name for ds in context.sources.all()]:
        datasource = context.sources.add_pandas(datasource_name)
    else:
        datasource = context.get_datasource(datasource_name)

    csv_path = Path(__file__).parent / "orders_sample.csv"
    asset_name = "orders"
    try:
        asset = datasource.get_asset(asset_name)
    except LookupError:
        asset = datasource.add_csv_asset(asset_name, filepath_or_buffer=str(csv_path))

    batch_request = asset.build_batch_request()

    # Suite
    suite_name = "orders_v1"
    suite = context.add_or_update_expectation_suite(expectation_suite_name=suite_name)
    validator = context.get_validator(
        batch_request=batch_request,
        expectation_suite_name=suite_name,
    )

    validator.expect_column_values_to_not_be_null("order_id")
    validator.expect_column_values_to_be_unique("order_id")
    validator.expect_column_values_to_be_between(
        "amount", min_value=0, max_value=100000
    )
    validator.expect_column_values_to_match_regex(
        "email",
        r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$",
        mostly=0.99,  # 99% rows должны соответствовать (1% NULLs OK)
    )
    validator.expect_column_values_to_be_in_set(
        "country", ["US", "CA", "UK", "DE", "FR"]
    )
    validator.expect_table_row_count_to_be_between(
        min_value=100, max_value=10_000_000
    )

    validator.save_expectation_suite(discard_failed_expectations=False)
    print(f"Saved suite '{suite_name}' with {len(suite.expectations)} expectations")


if __name__ == "__main__":
    main()
