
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

sales = df[
    df["TYPE"].isin(["SALE", "Sale"])
].copy()

# 3. Date parsing function
def parse_dates(series):
    s = series.astype("string").str.strip()

    iso = s.str.match(
        r"^\d{4}-\d{2}-\d{2}$",
        na=False
    )

    result = pd.Series(
        pd.NaT,
        index=s.index,
        dtype="datetime64[ns]"
    )

    result.loc[iso] = pd.to_datetime(
        s.loc[iso],
        format="%Y-%m-%d",
        errors="coerce"
    )

    result.loc[~iso] = pd.to_datetime(
        s.loc[~iso],
        format="mixed",
        dayfirst=True,
        errors="coerce"
    )

    return result

# 4. Parse sale and payment dates
sales["SALE_DATE"] = parse_dates(
    sales["TXN_DATE"]
)

sales["PAYMENT_DATE"] = parse_dates(
    sales["PAY_DATE"]
)

# 5. Calculate payment delay
sales["PAYMENT_DELAY_DAYS"] = (
    sales["PAYMENT_DATE"] - sales["SALE_DATE"]
).dt.days

# 6. Identify review conditions
missing_payment = sales["PAYMENT_DATE"].isna()
invalid_sale = sales["SALE_DATE"].isna()

negative_delay = (
    sales["PAYMENT_DELAY_DAYS"].notna()
    & sales["PAYMENT_DELAY_DAYS"].lt(0)
)

missing_buyer = (
    sales["PARTY_CODE"].isna()
    | sales["PARTY_CODE"].astype("string").str.strip().eq("")
)

# 7. Assign record status
sales["STATUS"] = "VALID"

sales.loc[
    invalid_sale,
    "STATUS"
] = "INVALID_SALE_DATE"

sales.loc[
    missing_payment,
    "STATUS"
] = "MISSING_PAYMENT_DATE"

sales.loc[
    negative_delay,
    "STATUS"
] = "NEGATIVE_DELAY_REVIEW"

sales.loc[
    missing_buyer,
    "STATUS"
] = "MISSING_BUYER_CODE"

# 8. Select valid records for buyer-wise calculation
valid_dates = (
    ~invalid_sale
    & ~missing_payment
    & ~negative_delay
)

valid_paid = sales.loc[valid_dates].copy()

valid_buyer_records = valid_paid.loc[
    ~missing_buyer.loc[valid_dates]
].copy()

# 9. Calculate buyer-wise payment delay
report = (
    valid_buyer_records
    .groupby("PARTY_CODE")
    .agg(
        PAID_TRANSACTION_COUNT=("PAYMENT_DELAY_DAYS", "count"),
        AVG_PAYMENT_DELAY_DAYS=("PAYMENT_DELAY_DAYS", "mean"),
        MEDIAN_PAYMENT_DELAY_DAYS=("PAYMENT_DELAY_DAYS", "median"),
        MAX_PAYMENT_DELAY_DAYS=("PAYMENT_DELAY_DAYS", "max")
    )
    .reset_index()
)

report["AVG_PAYMENT_DELAY_DAYS"] = (
    report["AVG_PAYMENT_DELAY_DAYS"].round(2)
)

# 10. Save reports
out = Path("outputs/measures")
out.mkdir(parents=True, exist_ok=True)

report.to_csv(
    out / "buyer_payment_delay_preliminary.csv",
    index=False
)

# Privacy-safe review report
safe_columns = [
    "TXN_DATE",
    "PAY_DATE",
    "TXN_NO",
    "PARTY_CODE",
    "PAYMENT_DELAY_DAYS",
    "STATUS"
]

sales[safe_columns].to_csv(
    out / "buyer_payment_delay_review.csv",
    index=False
)

# 11. Print summary
print("Buyer Payment Delay preliminary report created.")

print("Total sale records:", len(sales))
print("Valid payment records:", len(valid_paid))
print("Buyer-wise records used:", len(valid_buyer_records))

print("Missing payment dates:", int(missing_payment.sum()))
print("Invalid sale dates:", int(invalid_sale.sum()))
print("Negative delays:", int(negative_delay.sum()))
print("Missing buyer codes:", int(missing_buyer.sum()))

print("Buyer groups:", len(report))

print(
    "Saved:",
    out / "buyer_payment_delay_preliminary.csv"
)

print("\nFirst 10 rows:")
print(report.head(10).to_string(index=False))
