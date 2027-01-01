import pandas as pd
import glob
from pathlib import Path

files = sorted(glob.glob("data/*.csv"))
if not files:
    raise FileNotFoundError("No source CSV files found in data/")

df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)

q = pd.to_numeric(df["QTY"], errors="coerce")
r = pd.to_numeric(df["RATE"], errors="coerce")
a = pd.to_numeric(df["AMOUNT"], errors="coerce")
u = df["UNIT"].astype("string").str.strip().str.lower()

kg_factor = {"bags": 70, "bag": 70, "kg": 1, "kgs": 1,
             "qtl": 100, "quintal": 100, "quintals": 100}
qtl_factor = {"bags": 0.7, "bag": 0.7, "kg": 0.01, "kgs": 0.01,
              "qtl": 1, "quintal": 1, "quintals": 1}

kg = q * u.map(kg_factor)
qtl = q * u.map(qtl_factor)

expected = (kg * r).where(r < 300, qtl * r)

valid = (
    q.notna() & r.notna() & a.notna()
    & kg.notna() & qtl.notna()
    & q.gt(0) & r.gt(0) & a.gt(0)
)

ratio = a / expected
needs_review = (~ratio.between(0.95, 1.05)) | (~valid)

review = df.loc[
    needs_review,
    ["TXN_DATE", "TYPE", "VARIETY", "GRADE", "QTY", "UNIT", "RATE", "AMOUNT"]
].copy()

review["EXPECTED_AMOUNT"] = expected.loc[review.index].round(2)
review["AMOUNT_RATIO"] = ratio.loc[review.index].round(3)
review["REVIEW_STATUS"] = "PENDING INVESTIGATION"

Path("outputs/measures").mkdir(parents=True, exist_ok=True)
review.to_csv("outputs/measures/amount_reconciliation_review.csv", index=False)

print("Exception report created.")
print("Total source records:", len(df))
print("Records requiring review:", len(review))
print("Saved: outputs/measures/amount_reconciliation_review.csv")
