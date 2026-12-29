"""FastAPI backend connecting React dashboard scaffolding directly to dbt unit economics views."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import duckdb
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

ROOT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = ROOT_DIR / "data" / "week3_finops.duckdb"

app = FastAPI(title="FinOpsFlow Week 3 API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _get_con() -> duckdb.DuckDBPyConnection:
    if not DB_PATH.exists():
        raise HTTPException(status_code=503, detail="Database not initialized. Run python run_week3.py first.")
    return duckdb.connect(str(DB_PATH), read_only=True)


@app.get("/api/health")
def health() -> dict[str, Any]:
    return {"status": "ok", "db_ready": DB_PATH.exists()}


@app.get("/api/overview")
def get_overview(target_date: str = Query(default="2026-12-08")) -> dict[str, Any]:
    con = _get_con()
    try:
        row = con.execute(
            """
            SELECT
                usage_date::VARCHAR,
                daily_active_users,
                api_calls,
                compute_cost_per_user,
                total_cost_per_user,
                baseline_compute_cost_per_user,
                baseline_total_cost_per_user,
                compute_unit_cost_delta_pct,
                total_unit_cost_delta_pct,
                deployment_version,
                deployment_note
            FROM main_analytics.fct_unit_economics
            WHERE customer_tier = 'Premium' AND usage_date = CAST(? AS DATE);
            """,
            [target_date],
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail=f"No telemetry found for {target_date}")

        totals = con.execute(
            """
            SELECT
                ROUND(SUM(total_allocated_cost), 2),
                SUM(daily_active_users),
                MIN(usage_date)::VARCHAR,
                MAX(usage_date)::VARCHAR
            FROM main_analytics.fct_unit_economics;
            """
        ).fetchone()
    finally:
        con.close()

    return {
        "period": {"start_date": totals[2], "end_date": totals[3]},
        "total_allocated_spend": float(totals[0]),
        "total_user_days": int(totals[1]),
        "premium_spotlight": {
            "question": f"How much cloud compute did it cost to support 1 Premium user on {row[0]}?",
            "usage_date": row[0],
            "daily_active_users": int(row[1]),
            "api_calls": int(row[2]),
            "compute_cost_per_user": float(row[3]),
            "total_cost_per_user": float(row[4]),
            "baseline_compute_cost_per_user": float(row[5]),
            "baseline_total_cost_per_user": float(row[6]),
            "compute_unit_cost_delta_pct": float(row[7]),
            "total_unit_cost_delta_pct": float(row[8]),
            "deployment_version": row[9],
            "deployment_note": row[10],
        },
    }


@app.get("/api/unit-economics")
def get_unit_economics() -> dict[str, Any]:
    con = _get_con()
    try:
        df = con.execute(
            """
            SELECT
                usage_date::VARCHAR AS usage_date,
                customer_tier,
                daily_active_users,
                api_calls,
                tier_demand_share,
                deployment_version,
                direct_compute_cost,
                allocated_shared_database_cost,
                allocated_shared_storage_cost,
                allocated_shared_network_cost,
                total_compute_cost,
                total_allocated_cost,
                compute_cost_per_user,
                total_cost_per_user,
                cost_per_1k_api_calls,
                compute_unit_cost_delta_pct
            FROM main_analytics.fct_unit_economics
            ORDER BY usage_date, customer_tier;
            """
        ).fetchdf()
    finally:
        con.close()
    return {"rows": df.to_dict(orient="records")}
