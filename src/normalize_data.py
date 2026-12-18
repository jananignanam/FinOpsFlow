import pandas as pd

# AWS ko padho aur naam ek jaisa karo
aws = pd.read_csv("data/raw/aws_cur.csv")
aws = aws.rename(columns={
    "UsageDate": "date",
    "ProductCode": "service",
    "BlendedCost": "cost",
    "Region": "region"
})
aws["cloud"] = "AWS"
aws["region"] = aws["region"].fillna("unknown")

# Azure ko padho aur naam ek jaisa karo
azure = pd.read_csv("data/raw/azure_billing.csv")
azure = azure.rename(columns={
    "UsageDate": "date",
    "ServiceName": "service",
    "Cost": "cost",
    "ResourceGroup": "region"
})
azure["cloud"] = "Azure"
azure["region"] = azure["region"].fillna("unknown")

# Dono ko jodo
final = pd.concat([aws, azure])
final.to_csv("data/processed/unified_billing.csv", index=False)

print(f"Ho gaya! Total rows: {len(final)}")
print(final.head())