import pandas as pd
import glob
from pathlib import Path

df = pd.concat(
    [pd.read_csv(f) for f in glob.glob("data/*.csv")],
    ignore_index=True
)

df["TYPE"] = df["TYPE"].astype(str).str.strip()
sales = df[df["TYPE"].isin(["SALE", "Sale"])].copy()

def parse_dates(series):
    s = series.astype("string").str.strip()
    iso = s.str.match(r"^\d{4}-\d{2}-\d{2}$")
    result = pd.Series(pd.NaT, index=s.index, dtype="datetime64[ns]")
    result.loc[iso] = pd.to_datetime(s[iso], format="%Y-%m-%d", errors="coerce")
    result.loc[~iso] = pd.to_datetime(s[~iso], format="mixed", dayfirst=True, errors="coerce")
    return result

sales["SALE_DATE"] = parse_dates(sales["TXN_DATE"])
sales["PAYMENT_DATE"] = parse_dates(sales["PAY_DATE"])

sales["PAYMENT_DELAY_DAYS"] = (
    sales["PAYMENT_DATE"] - sales["SALE_DATE"]
).dt.days

sales["STATUS"] = "VALID"
sales.loc[sales["PAYMENT_DATE"].isna(), "STATUS"] = "MISSING_PAYMENT_DATE"
sales.loc[sales["SALE_DATE"].isna(), "STATUS"] = "INVALID_SALE_DATE"
sales.loc[sales["PAYMENT_DELAY_DAYS"] < 0, "STATUS"] = "NEGATIVE_DELAY_REVIEW"

valid = sales[sales["STATUS"] == "VALID"].copy()

report = (
    valid.groupby("PARTY_CODE")
    .agg(
        PAID_TRANSACTION_COUNT=("PAYMENT_DELAY_DAYS", "count"),
        AVG_PAYMENT_DELAY_DAYS=("PAYMENT_DELAY_DAYS", "mean"),
        MEDIAN_PAYMENT_DELAY_DAYS=("PAYMENT_DELAY_DAYS", "median"),
        MAX_PAYMENT_DELAY_DAYS=("PAYMENT_DELAY_DAYS", "max")
    )
    .reset_index()
)

report["AVG_PAYMENT_DELAY_DAYS"] = report["AVG_PAYMENT_DELAY_DAYS"].round(2)

out = Path("outputs/measures")
out.mkdir(parents=True, exist_ok=True)

report.to_csv(out / "buyer_payment_delay_preliminary.csv", index=False)

print("Buyer Payment Delay report created.")
print("Total sale records:", len(sales))
print("Valid payment records:", len(valid))
print("Missing payment dates:", (sales["STATUS"] == "MISSING_PAYMENT_DATE").sum())
print("Invalid sale dates:", (sales["STATUS"] == "INVALID_SALE_DATE").sum())
print("Negative delays:", (sales["STATUS"] == "NEGATIVE_DELAY_REVIEW").sum())
print("Buyer groups:", len(report))
print("Saved: outputs/measures/buyer_payment_delay_preliminary.csv")
print("\nFirst 10 rows:")
print(report.head(10).to_string(index=False))
