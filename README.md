# FinOpsFlow — Week 2: FOCUS 1.0 Normalization & dbt Data Transformation

Week 2 milestone for **FinOpsFlow: Cloud Cost Intelligence & Unit Economics Engine**.

## Objectives Covered
1. **FOCUS 1.0 Standardization Engine (`src/focus_schema.py`, `src/focus_mapper.py`)**:
   - Enforces the strict FinOps Foundation **FOCUS 1.0** 42-column Apache Arrow schema.
   - Maps proprietary **AWS CUR** (`lineItem/UnblendedCost`, `savingsPlan/SavingsPlanEffectiveCost`, `product/servicecode`, `resourceTags/user:*`) and **Azure EA** (`CostInBillingCurrency`, `CostInUsd`, `MeterCategory`, JSON `Tags`) into unified `EffectiveCost`, `BilledCost`, `ListCost`, `ServiceCategory`, and canonical `Tags`.
2. **Normalization Audit (`src/focus_audit.py`)**:
   - Proves an AWS EC2 record and an Azure Virtual Machines record normalize identically to the 42-column FOCUS 1.0 format and semantics.
3. **dbt + DuckDB Transformation (`dbt_week2/`)**:
   - Loads unified FOCUS 1.0 Parquet into local DuckDB (`data/week2_focus.duckdb`).
   - Runs `dbt` models (`stg_focus_billing` -> `fct_daily_cloud_spend`) to aggregate unified cloud spend by **Day, Account, Provider, Business Unit, and ServiceCategory**, validated with `dbt test`.

## Quick Start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate  |  Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt

python run_week2.py
```
