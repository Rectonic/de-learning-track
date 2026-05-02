"""L10-06 — inject_failure.py: контролируемая поломка bronze CSV.

Записывает 30% NULL в email колонку для симуляции "schema drift / source bug".
Запусти ДО ingest pipeline, потом наблюдай как тесты ловят (или НЕ ловят).

Usage:
    python inject_failure.py --input data/customers.csv --pct 30
"""

from __future__ import annotations

import argparse
import csv
import random
import sys
from pathlib import Path


def inject_null_email(input_path: Path, output_path: Path, pct: int, seed: int) -> dict:
    random.seed(seed)
    total = 0
    nullified = 0

    with input_path.open("r", newline="") as fin, output_path.open("w", newline="") as fout:
        reader = csv.DictReader(fin)
        if "email" not in reader.fieldnames:
            print(f"ERROR: no 'email' column in {input_path}", file=sys.stderr)
            sys.exit(2)
        writer = csv.DictWriter(fout, fieldnames=reader.fieldnames)
        writer.writeheader()

        for row in reader:
            total += 1
            if random.randint(1, 100) <= pct:
                row["email"] = ""
                nullified += 1
            writer.writerow(row)

    return {
        "total_rows": total,
        "nullified_rows": nullified,
        "actual_pct": round(100 * nullified / total, 2) if total else 0,
        "input": str(input_path),
        "output": str(output_path),
    }


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True, type=Path)
    p.add_argument("--output", type=Path, default=None)
    p.add_argument("--pct", type=int, default=30, help="Percent rows to nullify")
    p.add_argument("--seed", type=int, default=42)
    args = p.parse_args()

    if args.output is None:
        args.output = args.input.with_name(args.input.stem + ".broken.csv")

    result = inject_null_email(args.input, args.output, args.pct, args.seed)
    print(
        f"[INJECT] nullified {result['nullified_rows']}/{result['total_rows']} "
        f"({result['actual_pct']}%) → {result['output']}"
    )
    print("Now run your ingest pipeline against the .broken.csv and observe alerts.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
