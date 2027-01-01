
import pandas as pd
import glob
from pathlib import Path

# 1. Load monthly CSV files
files = sorted(glob.glob("data/*.csv"))

if not files:
    raise FileNotFoundError("No CSV files found in data/")

df = pd.concat(
    [pd.read_csv(file) for file in files],
    ignore_index=True
)

# 2. Filter sale transactions
df["TYPE"] = df["TYPE"].astype("string").str.strip()

df = df[
    df["TYPE"].isin(["SALE", "Sale"])
].copy()

# 3. Parse transaction dates
raw_date = df["TXN_DATE"].astype("string").str.strip()

iso = raw_date.str.match(
    r"^\d{4}-\d{2}-\d{2}$",
    na=False
)

dates = pd.Series(
    pd.NaT,
    index=df.index,
    dtype="datetime64[ns]"
)

dates.loc[iso] = pd.to_datetime(
    raw_date.loc[iso],
    format="%Y-%m-%d",
    errors="coerce"
)

dates.loc[~iso] = pd.to_datetime(
    raw_date.loc[~iso],
    format="mixed",
    dayfirst=True,
    errors="coerce"
)

df["TXN_DATE"] = dates

# 4. Convert numeric columns
for col in ["QTY", "RATE", "AMOUNT"]:
    df[col] = pd.to_numeric(
        df[col],
        errors="coerce"
    )

# 5. Convert quantity into quintals
unit = (
    df["UNIT"]
    .astype("string")
    .str.strip()
    .str.lower()
)

qtl_factor = {
    "bags": 0.7,
    "bag": 0.7,
    "kg": 0.01,
    "kgs": 0.01,
    "qtl": 1,
    "quintal": 1,
    "quintals": 1
}

df["QTY_QTL"] = df["QTY"] * unit.map(qtl_factor)

# 6. Calculate expected amount for review
kg_factor = {
    "bags": 70,
    "bag": 70,
    "kg": 1,
    "kgs": 1,
    "qtl": 100,
    "quintal": 100,
    "quintals": 100
}

qty_kg = df["QTY"] * unit.map(kg_factor)

expected_amount = (
    qty_kg * df["RATE"]
).where(
    df["RATE"] < 300,
    df["QTY_QTL"] * df["RATE"]
)

ratio = df["AMOUNT"] / expected_amount

df["AMOUNT_REVIEW"] = (
    ~ratio.between(0.95, 1.05)
    | expected_amount.isna()
    | expected_amount.le(0)
)

# 7. Create month column
df["MONTH"] = (
    df["TXN_DATE"]
    .dt.to_period("M")
    .astype("string")
)

# 8. Identify valid records
valid_condition = (
    df["PARTY_CODE"].notna()
    & df["TXN_DATE"].notna()
    & df["QTY_QTL"].notna()
    & df["QTY_QTL"].gt(0)
    & df["AMOUNT"].notna()
    & df["AMOUNT"].gt(0)
)

valid = df.loc[valid_condition].copy()
review = df.loc[~valid_condition].copy()

# 9. Calculate buyer-wise average sale price
report = (
    valid
    .groupby(
        ["PARTY_CODE", "VARIETY"],
        dropna=False
    )
    .agg(
        TRANSACTION_COUNT=("AMOUNT", "size"),
        TOTAL_QTY_QTL=("QTY_QTL", "sum"),
        TOTAL_SALE_AMOUNT=("AMOUNT", "sum"),
        AMOUNT_REVIEW_COUNT=("AMOUNT_REVIEW", "sum")
    )
    .reset_index()
)

report["AVG_SALE_PRICE_PER_QTL"] = (
    report["TOTAL_SALE_AMOUNT"]
    / report["TOTAL_QTY_QTL"]
).round(2)

# 10. Save reports
out = Path("outputs/measures")
out.mkdir(parents=True, exist_ok=True)

report.to_csv(
    out / "average_sale_price_preliminary.csv",
    index=False
)

# Privacy-safe review file
safe_columns = [
    "TXN_DATE",
    "TYPE",
    "TXN_NO",
    "PARTY_CODE",
    "VARIETY",
    "GRADE",
    "QTY",
    "UNIT",
    "RATE",
    "AMOUNT",
    "QTY_QTL",
    "MONTH"
]

review[safe_columns].to_csv(
    out / "sale_records_excluded_for_review.csv",
    index=False
)

# 11. Display summary
print("Average Sale Price preliminary report created.")
print("Sale records loaded:", len(df))
print("Sale records used:", len(valid))
print("Records excluded for review:", len(review))
print("Groups created:", len(report))
print(
    "Records with amount review flags:",
    int(valid["AMOUNT_REVIEW"].sum())
)

print(
    "Saved:",
    out / "average_sale_price_preliminary.csv"
)

print("\nFirst 10 rows:")
print(report.head(10).to_string(index=False))
