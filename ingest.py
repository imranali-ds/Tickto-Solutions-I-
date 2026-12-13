"""CLI tool to ingest a customer buying-history spreadsheet (.xls/.xlsx/.csv) into NoSQL."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from src.analytics import compute_and_store_affinities
from src.ingestion import ingest_spreadsheet
from src.nosql_store import create_nosql_store


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Ingest a customer buying-history .xls/.xlsx/.csv dataset into NoSQL and compute affinities."
    )
    parser.add_argument("file", help="Path to the .xls, .xlsx, or .csv file")
    parser.add_argument("--sheet", default=None, help="Worksheet name (optional)")
    parser.add_argument(
        "--append",
        action="store_true",
        help="Append to existing transactions instead of replacing them",
    )
    parser.add_argument(
        "--data-dir",
        default=str(Path(__file__).resolve().parent / "data"),
        help="Directory for local NoSQL collections",
    )
    args = parser.parse_args()

    store = create_nosql_store(args.data_dir)
    batch = ingest_spreadsheet(
        store,
        args.file,
        sheet_name=args.sheet,
        replace_existing=not args.append,
    )
    summary = compute_and_store_affinities(store)
    print(json.dumps({"batch": batch, "kpis": summary["kpis"]}, indent=2))


if __name__ == "__main__":
    main()
