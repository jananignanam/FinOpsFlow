"""Week 1 Billing Ingestion: Obfuscated AWS CUR & Azure EA datasets to ZSTD Parquet."""

from __future__ import annotations

import hashlib
import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

AWS_RESOURCES = [
    ("111122223333", "Core-Platform-Prod", "AmazonEC2", "Amazon Elastic Compute Cloud", "USW2-BoxUsage:c6i.2xlarge", "RunInstances", "us-west-2a", "us-west-2", "i-0a9f4b2c81e701001", "Hrs", 0.34, 0.72, 1680.0, "Core SaaS", "Premium"),
    ("111122223333", "Core-Platform-Prod", "AmazonEKS", "Amazon Elastic Kubernetes Service", "USW2-EKS-EC2-PodHours", "RunPods", "us-west-2b", "us-west-2", "eks-premium-api-cluster-01", "Hrs", 0.192, 0.78, 1440.0, "Core SaaS", "Premium"),
    ("111122223333", "Core-Platform-Prod", "AmazonEC2", "Amazon Elastic Compute Cloud", "USW2-BoxUsage:m6i.large", "RunInstances", "us-west-2a", "us-west-2", "i-0b7e3c91d42002002", "Hrs", 0.096, 0.75, 2200.0, "Core SaaS", "Standard"),
    ("444455556666", "Shared-Infra-Prod", "AmazonRDS", "Amazon Relational Database Service", "USW2-InstanceUsage:db.r6g.4xlarge", "CreateDBInstance:0014", "us-west-2a", "us-west-2", "db-finops-core-aurora-primary", "Hrs", 2.08, 0.80, 480.0, "Shared Infrastructure", "Shared"),
    ("444455556666", "Shared-Infra-Prod", "AmazonS3", "Amazon Simple Storage Service", "USW2-TimedStorage-ByteHrs", "StandardStorage", None, "us-west-2", "s3-finops-lakehouse-prod", "GB-Mo", 0.023, 1.0, 18500.0, "Data Platform", "Shared"),
    ("777788889999", "Data-AI-Prod", "AmazonBedrock", "Amazon Bedrock", "USW2-Inference-Tokens", "InvokeModel", None, "us-west-2", "bedrock-copilot-inference-prod", "1K-Tokens", 0.015, 0.90, 42000.0, "AI Copilot", "Premium"),
]

AZURE_RESOURCES = [
    ("sub-1001-finops-app", "FinOps-App-Sub", "Virtual Machines", "Dv5 Series", "D8s v5", "az-mtr-vm-d8sv5", "vm-premium-api-01", "westus2", "westus2-1", "1 Hour", 0.384, 0.74, "Reservation", 960.0, "Core SaaS", "Premium"),
    ("sub-1001-finops-app", "FinOps-App-Sub", "Virtual Machines", "Bsv2 Series", "B4s v2", "az-mtr-vm-b4sv2", "vm-standard-worker-01", "westus2", "westus2-2", "1 Hour", 0.166, 0.85, "OnDemand", 1200.0, "Core SaaS", "Standard"),
    ("sub-2002-shared-platform", "Shared-Platform-Sub", "Azure SQL Database", "Hyperscale Gen5", "8 vCore", "az-mtr-sql-hs8", "sql-finops-shared/analytics-db", "westus2", None, "1 Hour", 1.65, 0.82, "Reservation", 360.0, "Shared Infrastructure", "Shared"),
    ("sub-3003-analytics-lake", "Analytics-Lake-Sub", "Storage", "Azure Data Lake Storage Gen2", "Hot LRS Data Stored", "az-mtr-adls-hot", "stfinopslakeprod", "westus2", None, "1 GB/Month", 0.021, 1.0, "OnDemand", 14000.0, "Data Platform", "Shared"),
    ("sub-3003-analytics-lake", "Analytics-Lake-Sub", "Azure OpenAI", "Cognitive Services", "GPT-4o Input/Output 1K Tokens", "az-mtr-aoai-gpt4o", "aoai-finops-copilot", "eastus", None, "1K Tokens", 0.012, 0.92, "OnDemand", 28000.0, "AI Copilot", "Enterprise"),
]


def ingest_aws_cur(output_dir: Path, start_date: date = date(2026, 11, 15), num_days: int = 30, seed: int = 42) -> Path:
    """Generate and ingest obfuscated AWS CUR billing rows into local ZSTD Parquet."""
    output_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)

    cols: dict[str, list] = {
        "identity/LineItemId": [],
        "bill/BillingEntity": [],
        "bill/PayerAccountId": [],
        "lineItem/UsageAccountId": [],
        "lineItem/UsageAccountName": [],
        "lineItem/LineItemType": [],
        "lineItem/UsageStartDate": [],
        "lineItem/UsageEndDate": [],
        "lineItem/ProductCode": [],
        "lineItem/UsageType": [],
        "lineItem/Operation": [],
        "lineItem/AvailabilityZone": [],
        "lineItem/ResourceId": [],
        "lineItem/UsageAmount": [],
        "lineItem/UnblendedRate": [],
        "lineItem/UnblendedCost": [],
        "pricing/publicOnDemandCost": [],
        "pricing/unit": [],
        "pricing/term": [],
        "product/servicecode": [],
        "product/servicename": [],
        "product/region": [],
        "savingsPlan/SavingsPlanEffectiveCost": [],
        "lineItem/CurrencyCode": [],
        "resourceTags/user:business_unit": [],
        "resourceTags/user:customer_tier": [],
    }

    for day_offset in range(num_days):
        day = start_date + timedelta(days=day_offset)
        for acc_id, acc_name, prod, svc, utype, op, az, reg, res_id, unit, rate, disc, daily_qty, bu, tier in AWS_RESOURCES:
            for hour in range(24):
                ts_start = datetime(day.year, day.month, day.day, hour, 0, 0, tzinfo=timezone.utc)
                ts_end = ts_start + timedelta(hours=1)
                qty = max(0.01, (daily_qty / 24.0) * float(rng.normal(1.0, 0.03)))
                od_cost = round(qty * rate, 6)
                eff_cost = round(od_cost * disc, 6)
                li_id = hashlib.md5(f"aws-{day}-{hour}-{res_id}".encode()).hexdigest()

                cols["identity/LineItemId"].append(li_id)
                cols["bill/BillingEntity"].append("AWS")
                cols["bill/PayerAccountId"].append("999900001111")
                cols["lineItem/UsageAccountId"].append(acc_id)
                cols["lineItem/UsageAccountName"].append(acc_name)
                cols["lineItem/LineItemType"].append("SavingsPlanCoveredUsage" if disc < 1.0 else "Usage")
                cols["lineItem/UsageStartDate"].append(ts_start)
                cols["lineItem/UsageEndDate"].append(ts_end)
                cols["lineItem/ProductCode"].append(prod)
                cols["lineItem/UsageType"].append(utype)
                cols["lineItem/Operation"].append(op)
                cols["lineItem/AvailabilityZone"].append(az)
                cols["lineItem/ResourceId"].append(res_id)
                cols["lineItem/UsageAmount"].append(round(qty, 4))
                cols["lineItem/UnblendedRate"].append(rate)
                cols["lineItem/UnblendedCost"].append(od_cost)
                cols["pricing/publicOnDemandCost"].append(od_cost)
                cols["pricing/unit"].append(unit)
                cols["pricing/term"].append("SavingsPlan" if disc < 1.0 else "OnDemand")
                cols["product/servicecode"].append(prod)
                cols["product/servicename"].append(svc)
                cols["product/region"].append(reg)
                cols["savingsPlan/SavingsPlanEffectiveCost"].append(eff_cost if disc < 1.0 else None)
                cols["lineItem/CurrencyCode"].append("USD")
                cols["resourceTags/user:business_unit"].append(bu)
                cols["resourceTags/user:customer_tier"].append(tier)

    out_path = output_dir / "aws_cur_billing.parquet"
    pq.write_table(pa.table(cols), out_path, compression="zstd")
    return out_path


def ingest_azure_billing(output_dir: Path, start_date: date = date(2026, 11, 15), num_days: int = 30, seed: int = 84) -> Path:
    """Generate and ingest obfuscated Azure EA billing rows into local ZSTD Parquet."""
    output_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)

    cols: dict[str, list] = {
        "BillingAccountId": [],
        "BillingAccountName": [],
        "SubscriptionId": [],
        "SubscriptionName": [],
        "UsageStartUtc": [],
        "UsageEndUtc": [],
        "BillingCurrencyCode": [],
        "MeterCategory": [],
        "MeterSubCategory": [],
        "MeterName": [],
        "MeterId": [],
        "ResourceName": [],
        "ResourceLocation": [],
        "AvailabilityZone": [],
        "Quantity": [],
        "UnitOfMeasure": [],
        "EffectivePrice": [],
        "PayGPrice": [],
        "CostInBillingCurrency": [],
        "CostInUsd": [],
        "PricingModel": [],
        "Tags": [],
    }

    for day_offset in range(num_days):
        day = start_date + timedelta(days=day_offset)
        for sub_id, sub_name, cat, subcat, mname, mid, rname, loc, az, uom, rate, disc, pmodel, daily_qty, bu, tier in AZURE_RESOURCES:
            for hour in range(24):
                ts_start = datetime(day.year, day.month, day.day, hour, 0, 0, tzinfo=timezone.utc)
                ts_end = ts_start + timedelta(hours=1)
                qty = max(0.01, (daily_qty / 24.0) * float(rng.normal(1.0, 0.03)))
                eff_price = round(rate * disc, 6)
                cost = round(qty * eff_price, 6)

                cols["BillingAccountId"].append("ea-99887766")
                cols["BillingAccountName"].append("Azure-Enterprise-EA")
                cols["SubscriptionId"].append(sub_id)
                cols["SubscriptionName"].append(sub_name)
                cols["UsageStartUtc"].append(ts_start)
                cols["UsageEndUtc"].append(ts_end)
                cols["BillingCurrencyCode"].append("USD")
                cols["MeterCategory"].append(cat)
                cols["MeterSubCategory"].append(subcat)
                cols["MeterName"].append(mname)
                cols["MeterId"].append(mid)
                cols["ResourceName"].append(rname)
                cols["ResourceLocation"].append(loc)
                cols["AvailabilityZone"].append(az)
                cols["Quantity"].append(round(qty, 4))
                cols["UnitOfMeasure"].append(uom)
                cols["EffectivePrice"].append(eff_price)
                cols["PayGPrice"].append(rate)
                cols["CostInBillingCurrency"].append(cost)
                cols["CostInUsd"].append(cost)
                cols["PricingModel"].append(pmodel)
                cols["Tags"].append(json.dumps({"business_unit": bu, "customer_tier": tier}))

    out_path = output_dir / "azure_ea_billing.parquet"
    pq.write_table(pa.table(cols), out_path, compression="zstd")
    return out_path
