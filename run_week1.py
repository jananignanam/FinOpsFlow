"""Run Week 1: Billing Ingestion to Parquet + DuckDB OLAP Setup."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from src.ingest_billing import ingest_aws_cur, ingest_azure_billing
from src.olap_setup import setup_duckdb_olap


def main() -> None:
    parser = argparse.ArgumentParser(description="FinOpsFlow Week 1: Billing Ingestion & DuckDB OLAP Setup")
    parser.add_argument("--scale-rows", type=int, default=2_000_000, help="Number of OLAP benchmark rows to query")
    args = parser.parse_args()

    root = Path(__file__).resolve().parent
    raw_dir = root / "data" / "raw"
    db_path = root / "data" / "week1_olap.duckdb"

    aws_parquet = ingest_aws_cur(raw_dir)
    azure_parquet = ingest_azure_billing(raw_dir)
    olap_report = setup_duckdb_olap(aws_parquet, azure_parquet, db_path, scale_rows=args.scale_rows)

    print(
        json.dumps(
            {
                "aws_parquet": str(aws_parquet),
                "azure_parquet": str(azure_parquet),
                "olap": olap_report,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
