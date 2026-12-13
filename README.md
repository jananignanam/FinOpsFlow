# FinOpsFlow — Week 1: Billing Ingestion & DuckDB OLAP Setup

Week 1 milestone for **FinOpsFlow: Cloud Cost Intelligence & Unit Economics Engine**.

## Objectives
1. **Billing Ingestion (`src/ingest_billing.py`)**:
   - Generates and ingests obfuscated mock **AWS Cost & Usage Report (CUR)** and **Azure Enterprise Agreement (EA)** datasets into ZSTD-compressed local Apache Parquet files (`data/raw/aws_cur_billing.parquet` and `data/raw/azure_ea_billing.parquet`).
   - Account IDs, subscription IDs, and line-item IDs are obfuscated/hashed (`999900001111`, `ea-99887766`, MD5 `identity/LineItemId`).
2. **OLAP Setup (`src/olap_setup.py`)**:
   - Spins up a local **DuckDB** columnar database (`data/week1_olap.duckdb`) optimized for analytical aggregations on millions of rows via zero-copy `read_parquet(...)`, physical pre-sorting for min/max columnar zonemap pruning, and multi-threaded vectorized execution.

## Quick Start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate  |  Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt

# Run Week 1 ingestion + DuckDB OLAP setup + 2,000,000-row aggregation check
python run_week1.py --scale-rows 2000000
```
