import os
import requests
import pandas as pd
from dotenv import load_dotenv

# Load the API key
load_dotenv()
api_key = os.getenv("CH_API_KEY")

# Load the shortlist made by get_owners.py
df = pd.read_csv("vets_shortlist.csv", dtype=str)
print(f"Starting companies: {len(df)}")


# ----- 1. Get each company's legal type (ltd, plc, charity etc.) -----
# Searching all active vets gives us the type for every company at once
url = "https://api.company-information.service.gov.uk/advanced-search/companies"
page_size = 5000
start = 0
types = {}   # company number -> company type

while True:
    search_filters = {"sic_codes": "75000", "company_status": "active", "size": page_size, "start_index": start}
    response = requests.get(url, auth=(api_key, ""), params=search_filters)

    if response.status_code != 200:
        print("Something went wrong:", response.text)
        raise SystemExit

    items = response.json().get("items", [])
    for company in items:
        types[company["company_number"]] = company.get("company_type")

    if len(items) < page_size:   # last page
        break
    start = start + page_size

df["company_type"] = df["company_number"].map(types)


# Empty column to record why a company was dropped (blank = kept)
df["dropped_because"] = None

# ----- 2. Filter 1: only private limited companies and LLPs -----
# This removes PLCs and charities (charities are usually "guarantee" companies)
allowed_types = ["ltd", "llp"]
wrong_type = ~df["company_type"].isin(allowed_types)
df.loc[wrong_type, "dropped_because"] = "company type: " + df["company_type"].fillna("unknown")


# ----- 3. Filter 2: names that look like suppliers, labs or consultants -----
not_practice_words = ["PHARM", "LABORATOR", "SUPPLIES", "SUPPLY", "SYSTEMS", "CONSULT", "DIAGNOSTIC", "NEWCO"]
pattern = "|".join(not_practice_words)
wrong_name = df["company_name"].str.contains(pattern, case=False) & df["dropped_because"].isna()
df.loc[wrong_name, "dropped_because"] = "name looks like a supplier, lab or consultant"


# ----- 4. Filter 3: names must look like a vet practice -----
practice_words = ["VET", "ANIMAL HOSPITAL", "ANIMAL CLINIC", "EQUINE", "CLINIC", "SURGERY", "HOSPITAL", "MILFEDDYGON", "PRACTICE", "REFERRALS", "ANIMAL DOCTOR", "ALL CREATURES", "& PARTNERS", "OUT OF HOURS"]
pattern = "|".join(practice_words)
no_vet_word = ~df["company_name"].str.contains(pattern, case=False) & df["dropped_because"].isna()
df.loc[no_vet_word, "dropped_because"] = "name has no vet word - check by eye"


# ----- 5. Save the practices we keep, and the ones we dropped (to check by eye) -----
kept = df[df["dropped_because"].isna()].drop(columns="dropped_because")
dropped = df[df["dropped_because"].notna()]

print(f"Dropped for company type: {wrong_type.sum()}")
print(f"Dropped for supplier/lab/consultant name: {wrong_name.sum()}")
print(f"Dropped for no vet word in name: {no_vet_word.sum()}")
print(f"Vet practices left: {len(kept)}")

kept.to_csv("vets_practices.csv", index=False)
dropped.to_csv("vets_dropped.csv", index=False)
print("Saved to vets_practices.csv (and the dropped ones to vets_dropped.csv)")
