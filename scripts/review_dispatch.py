import pandas as pd

d = pd.read_csv("data/processed/cleaned_transactions.csv")

dispatch = d[d["TYPE_CLEAN"] == "DISPATCH"].copy()

print("\n--- DISPATCH SUMMARY ---")
print("Total dispatch records:", len(dispatch))
print("\nVariety and unit summary:")
print(
    dispatch.groupby(["VARIETY_CLEAN", "UNIT_CLEAN"])
    .agg(records=("TXN_NO", "count"), quantity=("QTY_NUM", "sum"))
    .to_string()
)

print("\n--- DISPATCH REMARKS ---")
remarks = dispatch["REMARKS"].fillna("No remark").astype(str)
print(remarks.value_counts().head(25).to_string())

columns = [
    "TXN_NO", "TXN_DATE", "VARIETY", "VARIETY_CLEAN",
    "QTY", "UNIT", "RATE", "AMOUNT", "PARTY_NAME", "REMARKS"
]
available = [c for c in columns if c in dispatch.columns]

dispatch[available].to_csv(
    "reports/dispatch_review.csv", index=False
)

print("\nSample dispatch records:")
print(dispatch[available].head(20).to_string(index=False))

print("\nSaved: reports/dispatch_review.csv")
