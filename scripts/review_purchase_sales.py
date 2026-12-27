import pandas as pd

d = pd.read_csv("data/processed/cleaned_transactions.csv")

for category in ["PURCHASE", "SALE"]:
    x = d[d["TYPE_CLEAN"] == category].copy()
    print("\n---", category, "REVIEW ---")
    print("Records:", len(x))
    print("Date range:", x["TXN_DATE_CLEAN"].min(), "to", x["TXN_DATE_CLEAN"].max())

    cols = [
        "TXN_NO", "TXN_DATE", "TYPE", "VARIETY",
        "VARIETY_CLEAN", "QTY", "UNIT", "RATE",
        "AMOUNT", "PARTY_NAME", "REMARKS"
    ]
    cols = [c for c in cols if c in x.columns]
    print(x[cols].head(10).to_string(index=False))

