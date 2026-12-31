import pandas as pd
import glob
from pathlib import Path

files = glob.glob("data/*.csv")
df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)

q = pd.to_numeric(df["QTY"], errors="coerce")
r = pd.to_numeric(df["RATE"], errors="coerce")
a = pd.to_numeric(df["AMOUNT"], errors="coerce")
u = df["UNIT"].astype(str).str.strip().str.lower()

kg = q.where(u.eq("kg"), q * 70).where(~u.eq("qtl"), q * 100)
qtl = q.where(u.eq("qtl"), q / 100).where(~u.eq("bags"), q * 0.7)

expected = (kg * r).where(r < 300, qtl * r)
ratio = a / expected

review = df.loc[
    ~ratio.between(0.95, 1.05),
    ["TXN_DATE", "TYPE", "VARIETY", "GRADE", "QTY", "UNIT", "RATE", "AMOUNT"]
].copy()

review["EXPECTED_AMOUNT"] = expected.loc[review.index].round(2)
review["AMOUNT_RATIO"] = ratio.loc[review.index].round(3)
review["REVIEW_STATUS"] = "PENDING INVESTIGATION"

Path("outputs/measures").mkdir(parents=True, exist_ok=True)
review.to_csv("outputs/measures/amount_reconciliation_review.csv", index=False)

print("Exception report created.")
print("Records requiring review:", len(review))
print("Saved: outputs/measures/amount_reconciliation_review.csv")
