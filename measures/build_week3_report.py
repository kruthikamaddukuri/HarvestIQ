
from pathlib import Path
import pandas as pd

# 1. Output directory
out = Path("outputs/measures")
out.mkdir(parents=True, exist_ok=True)

# 2. Load generated reports
required_files = {
    "purchase": "average_purchase_price_preliminary.csv",
    "sale": "average_sale_price_preliminary.csv",
    "payment": "buyer_payment_delay_preliminary.csv",
    "payment_review": "buyer_payment_delay_review.csv",
    "stock": "monthly_stock_movement_preliminary.csv",
    "holding": "holding_gain_readiness.csv",
    "exceptions": "amount_reconciliation_review.csv"
}

for name, filename in required_files.items():
    if not (out / filename).exists():
        raise FileNotFoundError(
            f"Required report not found: {filename}"
        )

purchase = pd.read_csv(out / required_files["purchase"])
sale = pd.read_csv(out / required_files["sale"])
payment = pd.read_csv(out / required_files["payment"])
payment_review = pd.read_csv(out / required_files["payment_review"])
stock = pd.read_csv(out / required_files["stock"])
holding = pd.read_csv(out / required_files["holding"])
exceptions = pd.read_csv(out / required_files["exceptions"])

# 3. Purchase summary
purchase_count = int(
    purchase["TRANSACTION_COUNT"].sum()
)

if "AMOUNT_REVIEW_COUNT" in purchase.columns:
    purchase_flags = int(
        purchase["AMOUNT_REVIEW_COUNT"].sum()
    )
else:
    purchase_flags = "Not available in purchase output"

# 4. Sale summary
sale_count = int(
    sale["TRANSACTION_COUNT"].sum()
)

if "AMOUNT_REVIEW_COUNT" in sale.columns:
    sale_flags = int(
        sale["AMOUNT_REVIEW_COUNT"].sum()
    )
else:
    sale_flags = "Not available in sale output"

# 5. Payment delay summary
buyer_grouped_count = int(
    payment["PAID_TRANSACTION_COUNT"].sum()
)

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

payment_delays = pd.to_numeric(
    payment_review["PAYMENT_DELAY_DAYS"],
    errors="coerce"
)

payment_dates = parse_dates(
    payment_review["PAY_DATE"]
)

sale_dates = parse_dates(
    payment_review["TXN_DATE"]
)

missing_payment = int(payment_dates.isna().sum())
invalid_sale = int(sale_dates.isna().sum())

negative_delay = int(
    payment_delays.lt(0).sum()
)

payment_count = int(
    (
        payment_dates.notna()
        & sale_dates.notna()
        & payment_delays.ge(0)
    ).sum()
)

missing_buyer_code = (
    payment_count - buyer_grouped_count
)

# 6. Monthly stock summary
purchase_qty = float(
    stock["PURCHASE_QTY_QTL"].sum()
)

sale_qty = float(
    stock["SALE_QTY_QTL"].sum()
)

net_movement = float(
    stock["NET_MOVEMENT_QTL"].sum()
)

# 7. Holding readiness
holding_status = dict(
    zip(holding["INPUT"], holding["STATUS"])
)

# 8. Consolidated report
report = f"""# HarvestIQ – Week 3 Consolidated Measures Report

## Project
Bhavani Turmeric Traders – HarvestIQ

## Reporting Period
December 2025 – November 2026

## 1. Executive Summary

Preliminary calculations and measure documentation have been prepared for the five client measures.

Some measures remain provisional because business confirmations and required input data are pending.

## 2. Measure Results

### 2.1 Average Purchase Price

- Purchase records used: {purchase_count}
- Month-variety-grade groups: {len(purchase)}
- Amount review flags: {purchase_flags}
- Output: average_purchase_price_preliminary.csv
- Status: Preliminary. Variety and grade standardisation and amount exceptions require review.

### 2.2 Average Sale Price

- Sale records used: {sale_count}
- Buyer-variety groups: {len(sale)}
- Amount review flags: {sale_flags}
- Output: average_sale_price_preliminary.csv
- Status: Preliminary. Excluded records and variety classifications require review.

### 2.3 Buyer Payment Delay

- Valid payment records: {payment_count}
- Buyer-wise records used: {buyer_grouped_count}
- Valid payment records missing buyer code: {missing_buyer_code}
- Missing payment dates: {missing_payment}
- Invalid sale dates: {invalid_sale}
- Negative payment delays: {negative_delay}
- Buyer groups: {len(payment)}
- Output: buyer_payment_delay_preliminary.csv
- Status: Preliminary. Missing and negative delays require review.

### 2.4 Month-End Stock

- Purchase movement: {purchase_qty:.2f} quintals
- Sale movement: {sale_qty:.2f} quintals
- Net movement: {net_movement:.2f} quintals
- Months covered: {len(stock)}
- Output: monthly_stock_movement_preliminary.csv
- Status: Movement report only. Actual closing stock is not calculated because verified opening stock and adjustments are unavailable.

### 2.5 Holding Gain

- Output: holding_gain_readiness.csv
- Holding cost rule: Rs 90 per quintal per month.
- Polishing cost rule: Rs 150 per quintal once, where applicable.
- Status: Calculation blocked pending market benchmark data, FIFO inputs and business confirmations.

## 3. Data Quality and Exceptions

- Amount reconciliation review records: {len(exceptions)}
- Purchase amount review flags: {purchase_flags}
- Sale amount review flags: {sale_flags}
- Missing payment dates: {missing_payment}
- Negative payment delays: {negative_delay}

Amount review records are investigation candidates, not confirmed transaction errors.

Original raw CSV files have not been modified.

## 4. Pending Business Inputs

1. Meaning of Desp transactions.
2. Confirmed Finger and Bulb variety mapping.
3. Confirmed polished and unpolished grade mapping.
4. Verified opening stock and stock adjustments.
5. Erode monthly market benchmark prices.
6. FIFO lot allocation and old-crop stock details.
7. Review of amount reconciliation and payment exceptions.

## 5. Privacy

Buyer identifiers in analytical outputs use PARTY_CODE.

Farmer names and mobile numbers are not included in the consolidated report.

## 6. Output Files

- amount_reconciliation_review.csv
- average_purchase_price_preliminary.csv
- average_sale_price_preliminary.csv
- purchase_records_excluded_for_review.csv
- purchase_amount_review.csv
- sale_records_excluded_for_review.csv
- buyer_payment_delay_preliminary.csv
- buyer_payment_delay_review.csv
- monthly_stock_movement_preliminary.csv
- holding_gain_readiness.csv

## 7. Overall Status

Week 3 measure definitions, input mapping, preliminary calculations and readiness documentation have been prepared.

Actual month-end closing stock and holding gain remain pending.

Preliminary price and payment measures require exception review and business validation.

No unconfirmed business assumptions have been treated as approved final results.
"""

# 9. Save consolidated report
path = out / "week3_consolidated_measures_report.md"

path.write_text(
    report,
    encoding="utf-8"
)

# 10. Print summary
print("Week 3 consolidated report created.")
print("Saved:", path)

print("\nSummary:")
print("Purchase records:", purchase_count)
print("Sale records:", sale_count)
print("Valid payment records:", payment_count)
print("Buyer-wise payment records:", buyer_grouped_count)
print("Missing buyer codes:", missing_buyer_code)
print("Stock months:", len(stock))
print("Amount exceptions:", len(exceptions))

print("\nOpen the Markdown report in VS Code and review it.")
