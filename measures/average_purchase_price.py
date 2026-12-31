import pandas as pd
import glob
from pathlib import Path

files = glob.glob("data/*.csv")
df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)

df["TYPE"] = df["TYPE"].astype(str).str.strip()
df = df[df["TYPE"].isin(["PUR", "Purchase", "Kharid"])].copy()

df["TXN_DATE"] = df["TXN_DATE"].astype("string").str.strip()
iso = df["TXN_DATE"].str.match(r"^\d{4}-\d{2}-\d{2}$")
dates = pd.Series(pd.NaT, index=df.index, dtype="datetime64[ns]")
dates.loc[iso] = pd.to_datetime(df.loc[iso, "TXN_DATE"], format="%Y-%m-%d", errors="coerce")
dates.loc[~iso] = pd.to_datetime(df.loc[~iso, "TXN_DATE"], format="mixed", dayfirst=True, errors="coerce")
df["TXN_DATE"] = dates

df["QTY"] = pd.to_numeric(df["QTY"], errors="coerce")
df["RATE"] = pd.to_numeric(df["RATE"], errors="coerce")
df["AMOUNT"] = pd.to_numeric(df["AMOUNT"], errors="coerce")
unit = df["UNIT"].astype(str).str.strip().str.lower()

df["QTY_QTL"] = df["QTY"].where(unit.eq("qtl"), df["QTY"] / 100)
df.loc[unit.eq("bags"), "QTY_QTL"] = df.loc[unit.eq("bags"), "QTY"] * 0.7

kg = df["QTY"].where(unit.eq("kg"), df["QTY"] * 70)
kg = kg.where(~unit.eq("qtl"), df["QTY"] * 100)
expected = (kg * df["RATE"]).where(df["RATE"] < 300, df["QTY_QTL"] * df["RATE"])
ratio = df["AMOUNT"] / expected
df["AMOUNT_REVIEW"] = ~ratio.between(0.95, 1.05)

df["MONTH"] = df["TXN_DATE"].dt.to_period("M").astype(str)

valid = df.dropna(subset=["TXN_DATE", "QTY_QTL", "AMOUNT"]).copy()
valid = valid[valid["QTY_QTL"] > 0]

report = (
    valid.groupby(["MONTH", "VARIETY", "GRADE"], dropna=False)
    .agg(
        TRANSACTION_COUNT=("AMOUNT", "size"),
        TOTAL_QTY_QTL=("QTY_QTL", "sum"),
        TOTAL_PURCHASE_AMOUNT=("AMOUNT", "sum"),
        AMOUNT_REVIEW_COUNT=("AMOUNT_REVIEW", "sum")
    )
    .reset_index()
)

report["AVG_PURCHASE_PRICE_PER_QTL"] = (
    report["TOTAL_PURCHASE_AMOUNT"] / report["TOTAL_QTY_QTL"]
).round(2)

out = Path("outputs/measures")
out.mkdir(parents=True, exist_ok=True)
report.to_csv(out / "average_purchase_price_preliminary.csv", index=False)

print("Average Purchase Price preliminary report created.")
print("Purchase records used:", len(valid))
print("Groups created:", len(report))
print("Records with amount review flags:", int(valid["AMOUNT_REVIEW"].sum()))
print("Saved: outputs/measures/average_purchase_price_preliminary.csv")
print("\nFirst 10 rows:")
print(report.head(10).to_string(index=False))
