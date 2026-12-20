"""Week 1 OLAP Setup: Local DuckDB instance optimized for multi-million-row aggregations."""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

import duckdb


def setup_duckdb_olap(
    aws_parquet: Path,
    azure_parquet: Path,
    db_path: Path,
    scale_rows: int = 2_000_000,
) -> dict[str, Any]:
    """Load ingested Parquet into DuckDB and benchmark millions-of-rows OLAP aggregation."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(db_path))
    try:
        aws_sql = aws_parquet.resolve().as_posix().replace("'", "''")
        az_sql = azure_parquet.resolve().as_posix().replace("'", "''")

        con.execute("CREATE SCHEMA IF NOT EXISTS raw_billing;")

        # Pre-sort on timestamp & service columns for tight columnar zonemap pruning
        con.execute(
            f"""
            CREATE OR REPLACE TABLE raw_billing.aws_cur AS
            SELECT * FROM read_parquet('{aws_sql}')
            ORDER BY "lineItem/UsageStartDate", "product/servicecode";
            """
        )
        con.execute(
            f"""
            CREATE OR REPLACE TABLE raw_billing.azure_ea AS
            SELECT * FROM read_parquet('{az_sql}')
            ORDER BY UsageStartUtc, MeterCategory;
            """
        )

        seed_count = con.execute(
            "SELECT (SELECT COUNT(*) FROM raw_billing.aws_cur) + (SELECT COUNT(*) FROM raw_billing.azure_ea);"
        ).fetchone()[0]
        repeat_factor = max(1, (scale_rows // max(seed_count, 1)) + 1)

        t_build = time.perf_counter()
        con.execute(
            f"""
            CREATE OR REPLACE TABLE raw_billing.olap_scale_test AS
            WITH combined AS (
                SELECT
                    'AWS' AS provider,
                    "product/servicecode" AS service_code,
                    "lineItem/UsageStartDate" AS usage_ts,
                    COALESCE("savingsPlan/SavingsPlanEffectiveCost", "lineItem/UnblendedCost") AS effective_cost
                FROM raw_billing.aws_cur
                UNION ALL
                SELECT
                    'Azure' AS provider,
                    MeterCategory AS service_code,
                    UsageStartUtc AS usage_ts,
                    CostInUsd AS effective_cost
                FROM raw_billing.azure_ea
            )
            SELECT
                c.provider,
                c.service_code,
                c.usage_ts - ((r.idx % 12) * INTERVAL '30 days') AS usage_ts,
                c.effective_cost * (0.95 + (r.idx % 11) * 0.01) AS effective_cost
            FROM combined c
            CROSS JOIN range({repeat_factor}) AS r(idx)
            LIMIT {scale_rows};
            """
        )
        build_ms = round((time.perf_counter() - t_build) * 1000, 2)

        t_query = time.perf_counter()
        monthly_agg = con.execute(
            """
            SELECT
                strftime(date_trunc('month', usage_ts AT TIME ZONE 'UTC'), '%Y-%m') AS billing_month,
                provider,
                ROUND(SUM(effective_cost), 2) AS total_effective_cost,
                COUNT(*) AS rows_scanned
            FROM raw_billing.olap_scale_test
            GROUP BY 1, 2
            ORDER BY 1, 3 DESC;
            """
        ).fetchall()
        query_ms = round((time.perf_counter() - t_query) * 1000, 2)

        threads = con.execute("SELECT current_setting('threads');").fetchone()[0]
    finally:
        con.close()

    return {
        "duckdb_version": duckdb.__version__,
        "threads": int(threads),
        "db_path": str(db_path),
        "scale_rows": scale_rows,
        "build_ms": build_ms,
        "monthly_aggregation_ms": query_ms,
        "sample_aggregations": [
            {
                "billing_month": r[0],
                "provider": r[1],
                "total_effective_cost": float(r[2]),
                "rows_scanned": int(r[3]),
            }
            for r in monthly_agg[:6]
        ],
    }
