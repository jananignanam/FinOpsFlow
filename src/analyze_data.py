import pandas as pd

df = pd.read_csv("data/processed/unified_billing.csv")

print("=== Total Cost by Cloud ===")
print(df.groupby("cloud")["cost"].sum())

print("\n=== Total Cost by Service ===")
print(df.groupby("service")["cost"].sum().sort_values(ascending=False))

print("\n=== Total Cost by Region ===")
print(df.groupby("region")["cost"].sum())

print(f"\nGrand Total: ${df['cost'].sum():.2f}")