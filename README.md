# PE Deal Pipeline

A work-in-progress tool for sourcing, screening and valuing UK private equity targets using Companies House data.

I'm building this to learn more about AI and private equity.

## Pipeline (run in this order)

1. `get_all_vets.py` – download every active vet company (SIC 75000) → `vets.csv`
2. `screen_vets.py` – keep 5+ year old vets, drop non-vets by name → `vets_screened.csv`
3. `get_accounts_type.py` – look up each company's accounts type → `vets_with_accounts.csv`
4. `filter_by_size.py` – remove micro, dormant and group-owned practices → `vets_targets.csv`
5. `get_owners.py` – look up owners and directors, shortlist owners aged 55+ → `vets_owners.csv`, `vets_shortlist.csv` (saves as it goes; re-run to resume)
6. `filter_vet_practices.py` – keep only private limited companies/LLPs whose name looks like a vet practice → `vets_practices.csv` (dropped ones, with the reason, in `vets_dropped.csv`)
7. `rank_targets.py` – score the practices out of 100 (owner age 40, size 25, number of owners 20, years trading 15) → `vets_ranked.csv`

`lbo_basic.py` is a standalone LBO calculator (MOIC and IRR).
