import pandas as pd

d = pd.read_csv("data/processed/cleaned_transactions.csv")

dup = d[d["TXN_NO"].duplicated(keep=False)].copy()
compare_cols = [
    "TXN_NO", "TXN_DATE_CLEAN", "TYPE_CLEAN",
    "VARIETY_CLEAN", "QTY_NUM", "UNIT_CLEAN",
    "RATE", "AMOUNT", "PARTY_NAME", "REMARKS"
]
compare_cols = [c for c in compare_cols if c in dup.columns]

print("\n--- DUPLICATE ID GROUPS ---")
for txn, group in dup.groupby("TXN_NO"):
    print("\nTransaction:", txn)
    print(group[compare_cols].to_string(index=False))
    print("Exact duplicate rows:", group.duplicated().sum())

print("\n--- TEST / SAMPLE PARTY NAMES ---")
mask = d["PARTY_NAME"].fillna("").astype(str).str.contains(
    "test|sample|dummy", case=False, regex=True
)
print(d.loc[mask, compare_cols].to_string(index=False))

print("\n--- DUPLICATE REVIEW COMPLETE ---")
