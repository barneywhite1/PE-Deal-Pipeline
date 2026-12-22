import pandas as pd

# Load the vet practices left after filter_vet_practices.py
df = pd.read_csv("vets_practices.csv", dtype=str)
print(f"Companies to rank: {len(df)}")

today = pd.Timestamp.today()


# ----- Helper: turn a number into a 0-1 scale between a low and a high value -----
# e.g. scale(62, 55, 70) = 0.47, anything at or below 55 = 0, at or above 70 = 1
def scale(value, low, high):
    fraction = (value - low) / (high - low)
    return min(max(fraction, 0), 1)


# ----- 1. Owner age (40 points): older owners are more likely to sell soon -----
def owner_age_points(row):
    age = int(row["oldest_owner_age"])
    return 40 * scale(age, 55, 70)


# ----- 2. Size (25 points): the type of accounts a company files hints at its size -----
# Bigger companies have to file fuller accounts. This is only a rough guide,
# because a small company can choose to file full accounts too.
size_points_by_type = {
    "group": 25,
    "full": 25,
    "medium": 25,
    "small": 15,
    "audited-abridged": 15,
    "total-exemption-full": 8,
    "unaudited-abridged": 8,
    "abridged": 8,
    "total-exemption-small": 8,
}

def size_points(row):
    return size_points_by_type.get(row["accounts_type"], 0)   # anything else = 0


# ----- 3. Number of owners (20 points): fewer owners = a simpler deal -----
def owner_count_points(row):
    owners = int(row["num_owners"])
    if owners <= 2:
        return 20
    elif owners == 3:
        return 10
    else:
        return 5


# ----- 4. Years trading (15 points): a longer track record = more established -----
# Everyone here is already 5+ years old; 25+ years gets full points
def years_trading_points(row):
    created = pd.to_datetime(row["date_created"])
    years = (today - created).days / 365.25
    return 15 * scale(years, 5, 25)


# ----- Work out the points for every company -----
df["owner_age_points"] = df.apply(owner_age_points, axis=1).round(1)
df["size_points"] = df.apply(size_points, axis=1)
df["owner_count_points"] = df.apply(owner_count_points, axis=1)
df["years_trading_points"] = df.apply(years_trading_points, axis=1).round(1)

df["score"] = (
    df["owner_age_points"]
    + df["size_points"]
    + df["owner_count_points"]
    + df["years_trading_points"]
).round(1)

# ----- Sort best first, number them, and save -----
df = df.sort_values("score", ascending=False)
df.insert(0, "rank", range(1, len(df) + 1))
df.to_csv("vets_ranked.csv", index=False)

print()
print("Top 10 targets:")
print(df[["rank", "company_name", "oldest_owner_age", "accounts_type", "num_owners", "score"]].head(10).to_string(index=False))
print()
print(f"Saved {len(df)} ranked companies to vets_ranked.csv")
