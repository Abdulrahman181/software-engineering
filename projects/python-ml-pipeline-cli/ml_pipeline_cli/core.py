from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Sequence


def profile_csv(path: str | Path) -> dict[str, object]:
    """Profile a UTF-8 CSV file and return a stable JSON-compatible report."""
    csv_path = Path(path)
    if not csv_path.is_file():
        raise FileNotFoundError(csv_path)

    with csv_path.open("r", newline="", encoding="utf-8-sig") as csv_file:
        reader = csv.DictReader(csv_file, strict=True)
        columns = reader.fieldnames or []

        if len(columns) != len(set(columns)):
            duplicates = sorted({name for name in columns if columns.count(name) > 1})
            raise ValueError(f"Duplicate CSV columns: {', '.join(duplicates)}")

        rows: list[dict[str, str | None]] = []
        try:
            for row_number, row in enumerate(reader, start=2):
                if None in row:
                    raise ValueError(f"CSV row {row_number} has more fields than its header")
                rows.append(row)
        except csv.Error as exc:
            raise ValueError(f"Invalid CSV: {exc}") from exc

    missing_values = {
        column: sum(
            value is None or not value.strip()
            for value in (row.get(column) for row in rows)
        )
        for column in columns
    }
    return {
        "rows": len(rows),
        "columns": list(columns),
        "missing_values": missing_values,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Profile a CSV file for machine-learning pipeline validation."
    )
    parser.add_argument("input", nargs="?", type=Path, help="CSV file to profile")
    parser.add_argument("--input", dest="input_option", type=Path, help="CSV file to profile")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    input_path = args.input_option or args.input
    if input_path is None:
        parser.error("an input CSV file is required")

    try:
        report = profile_csv(input_path)
    except (FileNotFoundError, OSError, UnicodeDecodeError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
