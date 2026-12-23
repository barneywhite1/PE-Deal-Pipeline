# PE Deal Pipeline

A Python tool that **sources, screens, ranks and values UK private equity targets** using free public data from the Companies House API.

Version 1 focuses on one sector, **independent veterinary practices**, which have been one of the most active areas for PE "buy-and-build" strategies in the UK. The question it answers:

> *Which independent vet practices are most likely to be open to a sale, and what could a PE buyer make from buying one?*

I built this to learn more about private equity deal sourcing and about using Python and AI tools in finance.

---

## Results

### The screening funnel

| Stage | Companies | What was removed |
|---|---|---|
| All active UK companies registered as veterinary activities (SIC 75000) | **5,837** | |
| Vet code only, 5+ years old, not micro, dormant or a group subsidiary | **1,963** | 3,874 too young, too small, mixed-activity, subsidiaries or obvious non-vets (groomers, kennels, sitters) |
| Owned by individuals, not another company | **1,258** | 705 owned by a corporate group |
| At least one owner aged 55+ (succession potential) | **544** | 714 with younger owners or no owner data |
| Genuine vet practices (private limited / LLP, practice-like name) | **304** | 240 suppliers, labs, charities, PLCs, chain joint ventures and non-practice businesses |

The 304 practices are then **scored out of 100** and ranked.

### Example valuation (LBO)

I chose a top-ranked target, an independent veterinary hospital with 37 staff, valued with the `lbo_basic.py` script:

| | Base case |
|---|---|
| Estimated EBITDA | £0.40m |
| Purchase price (7x EBITDA) | £2.80m |
| Debt (3x EBITDA) / PE equity | £1.20m / £1.60m |
| Exit after 5 years (EBITDA growing 5% a year) | £5.11m at 10x |
| **Returns, sold as part of a larger group (10x)** | **3.14x MOIC, 25.7% IRR** |
| **Returns, sold on its own (7x)** | **2.18x MOIC, 16.9% IRR** |

The gap between the two exits shows **multiple arbitrage**: why consolidators buy small practices cheaply and sell them on as part of a larger group.

---

## How it works

Run the scripts in this order. Each one reads the previous step's CSV and saves a new one.

| # | Script | What it does | Output |
|---|---|---|---|
| 1 | `get_all_vets.py` | Downloads every active company with SIC code 75000 (veterinary activities) | `vets.csv` |
| 2 | `screen_vets.py` | Keeps companies with only the vet code, at least 5 years old, and drops obvious non-vets by name (groomers, kennels, sitters) | `vets_screened.csv` |
| 3 | `get_accounts_type.py` | Looks up each company's accounts type as a guide to size | `vets_with_accounts.csv` |
| 4 | `filter_by_size.py` | Removes micro-entities, dormant companies and subsidiaries of larger groups | `vets_targets.csv` |
| 5 | `get_owners.py` | Looks up owners (persons with significant control) and directors, works out ages, and shortlists independently owned companies with an owner aged 55+. Saves as it goes, so it can resume if interrupted | `vets_owners.csv`, `vets_shortlist.csv` |
| 6 | `filter_vet_practices.py` | Keeps only private limited companies and LLPs whose name looks like a vet practice. Dropped companies are saved with the reason, so they can be checked by eye | `vets_practices.csv`, `vets_dropped.csv` |
| 7 | `rank_targets.py` | Scores each practice out of 100 and ranks them | `vets_ranked.csv` |
| – | `lbo_basic.py` | LBO model with yearly interest, tax, reinvestment and debt paydown | printed results |

### Scoring (out of 100)

| Factor | Points | Why it matters |
|---|---|---|
| Owner age | 40 | Older owners are more likely to be planning a sale (55 scores 0, 70+ scores the full 40) |
| Size (accounts type) | 25 | Larger practices are more valuable platforms |
| Number of owners | 20 | Fewer owners means a simpler deal |
| Years trading | 15 | A longer track record suggests a more established business |

### Estimating EBITDA

Most small companies file balance-sheet-only accounts, so EBITDA has to be **estimated** at the sourcing stage. This project uses two methods and cross-checks them:

1. **From employees:** employees × revenue per employee × EBITDA margin
2. **From net assets:** (change in net assets + dividends) ÷ (1 − tax rate) + interest + depreciation

---

## Limitations

- **EBITDA is estimated, not reported.** Real figures would come from the seller's management accounts during due diligence.
- **The name filter is imperfect.** Some genuine practices with unusual names are dropped, so `vets_dropped.csv` is kept for manual review.
- **Size is measured roughly.** Accounts type does not separate practices well, so most top-ranked practices currently score similarly on size.
- **LBO assumptions are illustrative**, for example the 9% interest rate, 15% reinvestment and 5% growth.

## Next steps

- Automatically pull **employee numbers and net assets** for every practice from their digital (iXBRL) accounts, to improve the size score and estimate EBITDA for all 304 practices.
- Build a **buy-and-build model**: acquire several practices at around 7x, combine them, and exit the group at a higher multiple.
- Extend the pipeline to other fragmented sectors, such as dental practices.

---

## Setup

1. Install Python 3 and the required libraries:
   ```bash
   pip install -r requirements.txt
   ```
2. Get a free API key from the [Companies House Developer Hub](https://developer.company-information.service.gov.uk/).
3. Copy `.env.example` to `.env` and add your key.
4. Run the scripts in the order above.

The `exploration/` folder contains my first experiments with the Companies House API.

Data from Companies House is public. Output CSVs are not committed to this repository.
