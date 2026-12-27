import pandas as pd

d = pd.read_csv("data/processed/cleaned_transactions.csv")

qty = pd.to_numeric(d["QTY_NUM"], errors="coerce").astype("float64")
is_kg = d["UNIT_CLEAN"].eq("KG")

d["QTY_STANDARD"] = qty.where(~is_kg, qty / 100)
d["STANDARD_UNIT"] = d["UNIT_CLEAN"].replace({"KG": "QTL"})

g = d.groupby(
    ["VARIETY_CLEAN", "STANDARD_UNIT", "TYPE_CLEAN"]
)["QTY_STANDARD"].sum().unstack(fill_value=0)

for col in ["PURCHASE", "SALE", "DISPATCH"]:
    if col not in g.columns:
        g[col] = 0.0

g["PROVISIONAL_BALANCE"] = g["PURCHASE"] - g["SALE"]

g = g.round(2)
g.to_csv("reports/stock_reconciliation_normalized.csv")

print(g.to_string())
print("\nSUCCESS: reports/stock_reconciliation_normalized.csv")
