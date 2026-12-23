# ===== LBO model: example target - an independent veterinary hospital (37 staff), BASE case =====
# All money is in £m

# ----- Assumptions -----
entry_ebitda = 0.4      # estimated EBITDA when the PE firm buys it (£400k)
entry_multiple = 7      # price paid = 7 x EBITDA
leverage = 3            # lender lends 3 x EBITDA
interest_rate = 0.09    # lender charges 9% a year on what is still owed
tax_rate = 0.25         # UK corporation tax
reinvestment = 0.15     # 15% of EBITDA spent each year on equipment and premises
ebitda_growth = 0.05    # EBITDA grows 5% a year
exit_multiple = 10      # sale price = 10 x EBITDA (sold as part of a bigger group); try 7 for a standalone sale
years = 5               # how long the PE firm owns it

# ----- Day 1: buying the company -----
purchase_price = entry_ebitda * entry_multiple
debt = entry_ebitda * leverage            # the loan
equity = purchase_price - debt            # the PE firm's own money

print(f"Purchase price: £{purchase_price:.2f}m")
print(f"Debt (loan):    £{debt:.2f}m  ({leverage}x EBITDA)")
print(f"PE firm puts in: £{equity:.2f}m")
print()

# ----- Years 1 to 5: running the company and paying down the loan -----
ebitda = entry_ebitda
print("Year | EBITDA | Interest | Tax  | Reinvest | Cash left | Debt repaid | Debt still owed")

for year in range(1, years + 1):
    ebitda = ebitda * (1 + ebitda_growth)          # profits grow
    interest = debt * interest_rate                # pay the lender interest
    tax = (ebitda - interest) * tax_rate           # tax on profit after interest
    spend = ebitda * reinvestment                  # keep the practice in good shape
    cash_left = ebitda - interest - tax - spend    # what is left over

    repaid = min(cash_left, debt)                  # use it to pay down the loan
    debt = debt - repaid

    print(f"{year:>4} | {ebitda:6.2f} | {interest:8.2f} | {tax:4.2f} | {spend:8.2f} | {cash_left:9.2f} | {repaid:11.2f} | {debt:15.2f}")

# ----- Year 5: selling the company -----
sale_price = ebitda * exit_multiple
money_back = sale_price - debt            # lender is repaid first, PE firm keeps the rest

moic = money_back / equity
irr = moic ** (1 / years) - 1

print()
print(f"Sale price:        £{sale_price:.2f}m")
print(f"Loan repaid at sale: £{debt:.2f}m")
print(f"PE firm gets back: £{money_back:.2f}m")
print(f"MOIC: {moic:.2f}x")
print(f"IRR: {irr:.1%}")