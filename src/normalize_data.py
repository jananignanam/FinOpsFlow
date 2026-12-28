import pandas as pd
import duckdb

# Study AWS and make the names consistent.
aws = pd.read_csv("data/raw/aws_cur.csv")
aws = aws.rename(columns={
    "UsageDate": "date",
    "ProductCode": "service",
    "BlendedCost": "cost",
    "Region": "region"
})
aws["cloud"] = "AWS"
aws["region"] = aws["region"].fillna("unknown")

# Read the Azure [documentation/content] and ensure the names are consistent.
azure = pd.read_csv("data/raw/azure_billing.csv")
azure = azure.rename(columns={
    "UsageDate": "date",
    "ServiceName": "service",
    "Cost": "cost",
    "ResourceGroup": "region"
})
azure["cloud"] = "Azure"
azure["region"] = azure["region"].fillna("unknown")

# Add the two together.
final = pd.concat([aws, azure])
final.to_csv("data/processed/unified_billing.csv", index=False)
duckdb.sql("COPY (SELECT * FROM 'data/processed/unified_billing.csv') TO 'data/processed/unified_billing.parquet' (FORMAT PARQUET)")
print("Parquet file saved!")
print(final.head())