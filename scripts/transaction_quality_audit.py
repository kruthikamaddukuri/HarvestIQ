import pandas as pd

d = pd.read_csv("data/processed/cleaned_transactions.csv")

print("\n--- DUPLICATE TRANSACTION IDs ---")
print("Duplicate TXN_NO rows:", d["TXN_NO"].duplicated().sum())
print(d[d["TXN_NO"].duplicated(keep=False)][["TXN_NO", "TXN_DATE", "TYPE_CLEAN"]].to_string(index=False))

print("\n--- TEST / SUSPICIOUS REMARKS ---")
mask = d["REMARKS"].fillna("").astype(str).str.contains(
    "test|sample|dummy", case=False, regex=True
)
print(d.loc[mask, ["TXN_NO", "TXN_DATE", "TYPE_CLEAN", "VARIETY_CLEAN", "QTY", "UNIT", "PARTY_NAME", "REMARKS"]].to_string(index=False))

print("\n--- MISSING IMPORTANT FIELDS ---")
for col in ["TXN_NO", "TXN_DATE_CLEAN", "TYPE_CLEAN", "VARIETY_CLEAN", "QTY_NUM", "UNIT_CLEAN"]:
    print(col, ":", d[col].isna().sum())

print("\n--- ZERO OR NEGATIVE QUANTITIES ---")
print(d[d["QTY_NUM"].isna() | (d["QTY_NUM"] <= 0)][
    ["TXN_NO", "TXN_DATE", "TYPE_CLEAN", "VARIETY_CLEAN", "QTY", "UNIT"]
].to_string(index=False))

print("\n--- AUDIT COMPLETE ---")
