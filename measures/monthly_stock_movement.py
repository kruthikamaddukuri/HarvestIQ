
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

# 2. Normalize transaction types
df["TYPE"] = df["TYPE"].astype("string").str.strip()

type_mapping = {
    "PUR": "Purchase",
    "Purchase": "Purchase",
    "Kharid": "Purchase",
    "SALE": "Sale",
    "Sale": "Sale"
}

df["MOVEMENT"] = df["TYPE"].map(type_mapping)

df = df[df["MOVEMENT"].notna()].copy()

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

# 4. Convert quantity into numeric format
df["QTY"] = pd.to_numeric(
    df["QTY"],
    errors="coerce"
)

unit = (
    df["UNIT"]
    .astype("string")
    .str.strip()
    .str.lower()
)

# 5. Convert all quantities into quintals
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

# 6. Identify valid and excluded records
valid_condition = (
    df["TXN_DATE"].notna()
    & df["QTY_QTL"].notna()
    & df["QTY_QTL"].gt(0)
)

valid = df.loc[valid_condition].copy()
excluded = df.loc[~valid_condition].copy()

# 7. Create month column
valid["MONTH"] = (
    valid["TXN_DATE"]
    .dt.to_period("M")
    .astype("string")
)

# 8. Calculate monthly purchase and sale movement
report = (
    valid.pivot_table(
        index="MONTH",
        columns="MOVEMENT",
        values="QTY_QTL",
        aggfunc="sum",
        fill_value=0
    )
    .reset_index()
)

for col in ["Purchase", "Sale"]:
    if col not in report.columns:
        report[col] = 0.0

report = report.rename(
    columns={
        "Purchase": "PURCHASE_QTY_QTL",
        "Sale": "SALE_QTY_QTL"
    }
)

# 9. Calculate net movement
report["NET_MOVEMENT_QTL"] = (
    report["PURCHASE_QTY_QTL"]
    - report["SALE_QTY_QTL"]
)

report["CUMULATIVE_NET_MOVEMENT_QTL"] = (
    report["NET_MOVEMENT_QTL"].cumsum()
)

# 10. Round quantity values
quantity_columns = [
    "PURCHASE_QTY_QTL",
    "SALE_QTY_QTL",
    "NET_MOVEMENT_QTL",
    "CUMULATIVE_NET_MOVEMENT_QTL"
]

report[quantity_columns] = (
    report[quantity_columns].round(2)
)

# 11. Save output
out = Path("outputs/measures")
out.mkdir(parents=True, exist_ok=True)

report.to_csv(
    out / "monthly_stock_movement_preliminary.csv",
    index=False
)

# 12. Print summary
print("Monthly Stock Movement preliminary report created.")

print("Purchase and sale records loaded:", len(df))
print("Valid movement records:", len(valid))
print("Records excluded for review:", len(excluded))

print(
    "Total purchase quantity (Qtl):",
    round(report["PURCHASE_QTY_QTL"].sum(), 2)
)

print(
    "Total sale quantity (Qtl):",
    round(report["SALE_QTY_QTL"].sum(), 2)
)

print(
    "Total net movement (Qtl):",
    round(report["NET_MOVEMENT_QTL"].sum(), 2)
)

print("Opening stock: NOT PROVIDED")
print("Actual closing stock: NOT CALCULATED")

print(
    "Saved:",
    out / "monthly_stock_movement_preliminary.csv"
)

print("\nMonthly report:")
print(report.to_string(index=False))
