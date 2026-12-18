import pandas as pd
import random
from datetime import datetime, timedelta

aws_data = []
for i in range(1000):
    aws_data.append({
        "UsageDate": (datetime.now() - timedelta(days=random.randint(0,30))).strftime("%Y-%m-%d"),
        "ProductCode": random.choice(["AmazonEC2", "AmazonS3", "AmazonRDS"]),
        "BlendedCost": round(random.uniform(0.5, 50.0), 4),
        "Region": random.choice(["us-east-1", "ap-south-1", None])
    })
pd.DataFrame(aws_data).to_csv("data/raw/aws_cur.csv", index=False)

azure_data = []
for i in range(1000):
    azure_data.append({
        "UsageDate": (datetime.now() - timedelta(days=random.randint(0,30))).strftime("%Y-%m-%d"),
        "ServiceName": random.choice(["Virtual Machines", "Storage", "SQL Database"]),
        "Cost": round(random.uniform(1.0, 80.0), 4),
        "ResourceGroup": random.choice(["rg-prod", "rg-dev", None])
    })
pd.DataFrame(azure_data).to_csv("data/raw/azure_billing.csv", index=False)

print("Dono CSV ban gaye!")