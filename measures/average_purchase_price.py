
import pandas as pd
import glob
from pathlib import Path

# 1. Load source files
files = sorted(glob.glob("data/*.csv"))

if not files:
    raise FileNotFoundError("No CSV files found in data/")

df = pd.concat(
    [pd.read_csv(file) for file in files],
    ignore_index=True
)

# 2. Filter purchase transactions
df["TYPE"] = df["TYPE"].astype("string").str.strip()

df = df[
    df["TYPE"].isin(["PUR", "Purchase", "Kharid"])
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

# 5. Normalize units and convert quantity
unit = (
    df["UNIT"]
    .astype("string")
    .str.strip()
    .str.lower()
)

kg_factor = {
    "bags": 70,
    "bag": 70,
    "kg": 1,
    "kgs": 1,
    "qtl": 100,
    "quintal": 100,
    "quintals": 100
}

qtl_factor = {
    "bags": 0.7,
    "bag": 0.7,
    "kg": 0.01,
    "kgs": 0.01,
    "qtl": 1,
    "quintal": 1,
    "quintals": 1
}

qty_kg = df["QTY"] * unit.map(kg_factor)
df["QTY_QTL"] = df["QTY"] * unit.map(qtl_factor)

# 6. Calculate expected transaction amount
# BRD: Rate below 300 is per kg.
# Rate 300 or above is per quintal.

expected_amount = (
    qty_kg * df["RATE"]
).where(
    df["RATE"] < 300,
    df["QTY_QTL"] * df["RATE"]
)

ratio = df["AMOUNT"] / expected_amount

# Flag invalid or mismatching amount calculations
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

# 8. Identify records usable for price calculation
valid_condition = (
    df["TXN_DATE"].notna()
    & df["QTY_QTL"].notna()
    & df["QTY_QTL"].gt(0)
    & df["AMOUNT"].notna()
    & df["AMOUNT"].gt(0)
)

valid = df.loc[valid_condition].copy()
excluded = df.loc[~valid_condition].copy()

# 9. Calculate weighted average purchase price
report = (
    valid
    .groupby(
        ["MONTH", "VARIETY", "GRADE"],
        dropna=False
    )
    .agg(
        TRANSACTION_COUNT=("AMOUNT", "size"),
        TOTAL_QTY_QTL=("QTY_QTL", "sum"),
        TOTAL_PURCHASE_AMOUNT=("AMOUNT", "sum"),
        AMOUNT_REVIEW_COUNT=("AMOUNT_REVIEW", "sum")
    )
    .reset_index()
)

report["AVG_PURCHASE_PRICE_PER_QTL"] = (
    report["TOTAL_PURCHASE_AMOUNT"]
    / report["TOTAL_QTY_QTL"]
).round(2)

# 10. Create output directory
out = Path("outputs/measures")
out.mkdir(parents=True, exist_ok=True)

# 11. Save preliminary purchase price report
report.to_csv(
    out / "average_purchase_price_preliminary.csv",
    index=False
)

# 12. Save privacy-safe excluded records
safe_columns = [
    "TXN_DATE",
    "TYPE",
    "TXN_NO",
    "VARIETY",
    "GRADE",
    "QTY",
    "UNIT",
    "RATE",
    "AMOUNT",
    "QTY_QTL",
    "MONTH"
]

excluded[safe_columns].to_csv(
    out / "purchase_records_excluded_for_review.csv",
    "purchase_amount_review.csv",
    index=False
)

# 13. Save privacy-safe amount review records
amount_review = valid.loc[
    valid["AMOUNT_REVIEW"]
].copy()

amount_review["EXPECTED_AMOUNT"] = (
    expected_amount.loc[amount_review.index].round(2)
)

amount_review["AMOUNT_RATIO"] = (
    ratio.loc[amount_review.index].round(3)
)

amount_review["REVIEW_STATUS"] = "PENDING INVESTIGATION"

amount_review[safe_columns + [
    "EXPECTED_AMOUNT",
    "AMOUNT_RATIO",
    "REVIEW_STATUS"
]].to_csv(
    out / "purchase_amount_review.csv",
    index=False
)

# 14. Print summary
print("Average Purchase Price preliminary report created.")

print("Purchase records loaded:", len(df))
print("Records used:", len(valid))
print("Records excluded for review:", len(excluded))
print("Groups created:", len(report))

print(
    "Records with amount review flags:",
    int(valid["AMOUNT_REVIEW"].sum())
)

print(
    "Saved:",
    out / "average_purchase_price_preliminary.csv"
)

print("\nFirst 10 rows:")
print(report.head(10).to_string(index=False))
