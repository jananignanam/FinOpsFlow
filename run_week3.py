"""Run Week 3: DAU Telemetry Join, dbt Shared-Cost Allocation, and FastAPI Verification."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import duckdb
from fastapi.testclient import TestClient

from backend.app import app
from src.focus_billing import generate_unified_focus
from src.telemetry import generate_telemetry


def _dbt_exe() -> str:
    scripts_dir = Path(sys.executable).resolve().parent
    for name in ("dbt.exe", "dbt"):
        cand = scripts_dir / name
        if cand.exists():
            return str(cand)
    return "dbt"


def main() -> None:
    root = Path(__file__).resolve().parent
    focus_parquet = generate_unified_focus(root / "data" / "focus")
    tel_parquet = generate_telemetry(root / "data" / "telemetry")
    db_path = root / "data" / "week3_finops.duckdb"
    dbt_dir = root / "dbt_week3"

    con = duckdb.connect(str(db_path))
    try:
        con.execute("CREATE SCHEMA IF NOT EXISTS raw_focus;")
        con.execute(f"CREATE OR REPLACE TABLE raw_focus.focus_billing AS SELECT * FROM read_parquet('{focus_parquet.as_posix()}');")
        con.execute(f"CREATE OR REPLACE TABLE raw_focus.telemetry_dau AS SELECT * FROM read_parquet('{tel_parquet.as_posix()}');")
    finally:
        con.close()

    env = os.environ.copy()
    env["FINOPSFLOW_WEEK3_DB"] = str(db_path.resolve())
    dbt_cmd = _dbt_exe()

    for step in ("run", "test"):
        res = subprocess.run([dbt_cmd, step, "--profiles-dir", str(dbt_dir)], cwd=str(dbt_dir), env=env, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"dbt {step} failed:\n{res.stdout}\n{res.stderr}")

    client = TestClient(app)
    overview = client.get("/api/overview?target_date=2026-12-08").json()
    ue_rows = client.get("/api/unit-economics").json()["rows"]

    print(json.dumps({
        "dbt_run_ok": True,
        "dbt_test_ok": True,
        "unit_economics_rows": len(ue_rows),
        "api_overview_tuesday": overview,
    }, indent=2))


if __name__ == "__main__":
    main()
