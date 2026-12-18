import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("data/processed/unified_billing.csv")

# Cloud wise graph
df.groupby("cloud")["cost"].sum().plot(kind="bar", color=["orange", "blue"])
plt.title("Total Cost by Cloud")
plt.ylabel("Cost ($)")
plt.tight_layout()
plt.savefig("data/processed/cost_by_cloud.png")
plt.show()

print("Graph ban gaya!")