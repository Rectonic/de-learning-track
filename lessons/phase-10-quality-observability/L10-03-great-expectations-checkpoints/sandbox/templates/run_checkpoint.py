"""L10-03 — run GX checkpoint и raise если fail.

Usage:
    python templates/run_checkpoint.py
"""

from __future__ import annotations

import sys

import great_expectations as gx


def main() -> int:
    context = gx.get_context()

    checkpoint_name = "orders_daily_validation"

    if checkpoint_name not in [c.name for c in context.list_checkpoints()]:
        context.add_or_update_checkpoint(
            name=checkpoint_name,
            validations=[
                {
                    "batch_request": {
                        "datasource_name": "retail360-batches",
                        "data_asset_name": "orders",
                    },
                    "expectation_suite_name": "orders_v1",
                }
            ],
            action_list=[
                {
                    "name": "store_validation_result",
                    "action": {"class_name": "StoreValidationResultAction"},
                },
                {
                    "name": "update_data_docs",
                    "action": {"class_name": "UpdateDataDocsAction"},
                },
            ],
        )

    result = context.run_checkpoint(checkpoint_name=checkpoint_name)

    print(f"Checkpoint success: {result.success}")
    print(f"Statistics: {result.run_results}")

    context.build_data_docs()
    print("Data Docs built. Open: great_expectations/uncommitted/data_docs/local_site/index.html")

    return 0 if result.success else 1


if __name__ == "__main__":
    sys.exit(main())
