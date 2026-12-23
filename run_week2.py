"""Run Week 2: FOCUS 1.0 Normalization, Normalization Audit, DuckDB Load, and dbt Run/Test."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import duckdb

from src.focus_audit import run_normalization_audit
from src.focus_mapper import normalize_to_unified_focus
from src.ingest_raw import generate_raw_billing


def _dbt_exe() -> str:
    scripts_dir = Path(sys.executable).resolve().parent
    for name in ("dbt.exe", "dbt"):
        cand = scripts_dir / name
        if cand.exists():
            return str(cand)
    return "dbt"


def main() -> None:
    root = Path(__file__).resolve().parent
    raw_dir = root / "data" / "raw"
    focus_dir = root / "data" / "focus"
    db_path = root / "data" / "week2_focus.duckdb"
    dbt_dir = root / "dbt_week2"

    # 1. Generate raw AWS CUR & Azure EA Parquet
    aws_raw, az_raw = generate_raw_billing(raw_dir)

    # 2. Normalize strictly to FOCUS 1.0 & run AWS EC2 vs Azure VM Audit
    focus_paths = normalize_to_unified_focus(aws_raw, az_raw, focus_dir)
    audit = run_normalization_audit(focus_paths["aws"], focus_paths["azure"])

    # 3. Load unified FOCUS Parquet into DuckDB
    con = duckdb.connect(str(db_path))
    try:
        con.execute("CREATE SCHEMA IF NOT EXISTS raw_focus;")
        unified_sql = focus_paths["unified"].as_posix().replace("'", "''")
        con.execute(
            f"""
            CREATE OR REPLACE TABLE raw_focus.focus_billing AS
            SELECT * FROM read_parquet('{unified_sql}')
            ORDER BY BillingPeriodStart, ChargePeriodStart, ProviderName, ServiceCategory;
            """
        )
    finally:
        con.close()

    # 4. Run dbt models and dbt tests
    env = os.environ.copy()
    env["FINOPSFLOW_WEEK2_DB"] = str(db_path.resolve())
    dbt_cmd = _dbt_exe()

    run_res = subprocess.run([dbt_cmd, "run", "--profiles-dir", str(dbt_dir)], cwd=str(dbt_dir), env=env, capture_output=True, text=True)
    if run_res.returncode != 0:
        raise RuntimeError(f"dbt run failed:\n{run_res.stdout}\n{run_res.stderr}")

    test_res = subprocess.run([dbt_cmd, "test", "--profiles-dir", str(dbt_dir)], cwd=str(dbt_dir), env=env, capture_output=True, text=True)
    if test_res.returncode != 0:
        raise RuntimeError(f"dbt test failed:\n{test_res.stdout}\n{test_res.stderr}")

    # 5. Query sample aggregated spend from dbt mart
    con = duckdb.connect(str(db_path), read_only=True)
    try:
        summary = con.execute(
            """
            SELECT provider_name, service_category, ROUND(SUM(effective_cost), 2) AS total_effective_cost
            FROM main_analytics.fct_daily_cloud_spend
            GROUP BY 1, 2
            ORDER BY 3 DESC
            LIMIT 6;
            """
        ).fetchall()
    finally:
        con.close()

    print(json.dumps({
        "focus_files": {k: str(v) for k, v in focus_paths.items()},
        "normalization_audit": audit,
        "dbt_run_ok": True,
        "dbt_test_ok": True,
        "top_spend_by_provider_and_category": [
            {"provider": r[0], "service_category": r[1], "effective_cost": float(r[2])}
            for r in summary
        ],
    }, indent=2))


if __name__ == "__main__":
    main()
