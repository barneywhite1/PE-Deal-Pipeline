import pandas as pd

# 1. Load the file (as text)
df = pd.read_csv("vets_with_accounts.csv", dtype=str)

# 2. Print how many companies we start with
print(f"Starting companies: {len(df)}")

# 3. Remove micro-entities and dormant companies
too_small = df["accounts_type"].isin(["micro-entity", "dormant"])
df = df[~too_small]

# 4. Print how many are left
print(f"After size filter: {len(df)}")

# 5. Remove practices already owned by a bigger group
owned_by_group = df["accounts_type"] == "audit-exemption-subsidiary"
df = df[~owned_by_group]
print(f"After subsidiary filter: {len(df)}")

# 6. Save the result
df.to_csv("vets_targets.csv", index=False)
print("Saved to vets_targets.csv")