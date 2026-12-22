import os
import time
import requests
import pandas as pd
from dotenv import load_dotenv

# Load the API key
load_dotenv()
api_key = os.getenv("CH_API_KEY")

base_url = "https://api.company-information.service.gov.uk/company"

# Load the target list, and test on the first 20 only
df = pd.read_csv("vets_targets.csv", dtype=str)
# df = df.head(20) This would be for a sample size of 20 companies, as an example run

# An owner this age or older might be thinking about selling
retirement_age = 55
today = pd.Timestamp.today()


# ----- Helper: ask Companies House, and wait if we are going too fast -----
def ask_companies_house(url):
    response = requests.get(url, auth=(api_key, ""), params={"items_per_page": 100})

    # 429 means "too many requests" - wait 5 minutes, then try once more
    if response.status_code == 429:
        print("Hit the rate limit, waiting 5 minutes...")
        time.sleep(300)
        response = requests.get(url, auth=(api_key, ""), params={"items_per_page": 100})

    time.sleep(0.5)

    if response.status_code != 200:
        return []
    return response.json().get("items", [])


# ----- Helper: work out someone's age from their birth month and year -----
def get_age(person):
    born = person.get("date_of_birth")
    if not born:
        return None
    age = today.year - born["year"]
    if today.month < born["month"]:
        age = age - 1   # not had their birthday yet this year
    return age


# ----- Resume: skip companies already saved in vets_owners.csv -----
# Each company is saved as soon as it is checked, so if the run stops
# (laptop sleeps, Wi-Fi drops), just run it again and it carries on.
# To start completely fresh, delete vets_owners.csv first.
output_file = "vets_owners.csv"

if os.path.exists(output_file):
    already_done = set(pd.read_csv(output_file, dtype=str)["company_number"])
    print(f"Found {len(already_done)} companies already checked, carrying on from there")
else:
    already_done = set()


# ----- Go through every company -----
for _, row in df.iterrows():
    number = row["company_number"]
    if number in already_done:
        continue

    # 1. Owners ("persons with significant control"), ignoring ones who have left
    owners = ask_companies_house(f"{base_url}/{number}/persons-with-significant-control")
    owners = [o for o in owners if not o.get("ceased_on")]

    people = [o for o in owners if o.get("kind") == "individual-person-with-significant-control"]
    companies = [o for o in owners if o.get("kind", "").startswith("corporate-entity")]

    owner_ages = [get_age(p) for p in people if get_age(p) is not None]
    oldest_owner_age = max(owner_ages) if owner_ages else None

    # 2. Directors, ignoring ones who have resigned
    officers = ask_companies_house(f"{base_url}/{number}/officers")
    directors = [o for o in officers if o.get("officer_role") == "director" and not o.get("resigned_on")]

    director_ages = [get_age(d) for d in directors if get_age(d) is not None]
    oldest_director_age = max(director_ages) if director_ages else None

    # 3. Is it a good target? Owned by people (not another company), and an owner is 55+
    owned_by_company = len(companies) > 0
    good_target = (
        not owned_by_company
        and oldest_owner_age is not None
        and oldest_owner_age >= retirement_age
    )

    # 4. Add the new columns to this company's row, and save it straight away
    result = row.to_dict()
    result.update({
        "num_owners": len(people),
        "owner_names": "; ".join(p.get("name", "") for p in people),
        "owned_by_company": "yes" if owned_by_company else "no",
        "oldest_owner_age": oldest_owner_age,
        "num_directors": len(directors),
        "oldest_director_age": oldest_director_age,
        "shortlist": "yes" if good_target else "no",
    })
    is_new_file = not os.path.exists(output_file)
    pd.DataFrame([result]).to_csv(output_file, mode="a", header=is_new_file, index=False)

    print(number, result["owner_names"], oldest_owner_age, result["shortlist"])


# ----- Build the shortlist from everything saved so far -----
df = pd.read_csv(output_file, dtype=str)
print(f"vets_owners.csv now has {len(df)} companies")

shortlist = df[df["shortlist"] == "yes"].copy()
shortlist["oldest_owner_age"] = shortlist["oldest_owner_age"].astype(int)
shortlist = shortlist.sort_values("oldest_owner_age", ascending=False)
shortlist.to_csv("vets_shortlist.csv", index=False)
print(f"Saved {len(shortlist)} shortlisted companies to vets_shortlist.csv")
