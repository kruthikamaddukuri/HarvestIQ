# -*- coding: cp1252 -*-
from pathlib import Path
import pandas as pd

out = Path("outputs/measures")
out.mkdir(parents=True, exist_ok=True)

purchase = pd.read_csv(out / "average_purchase_price_preliminary.csv")
sale = pd.read_csv(out / "average_sale_price_preliminary.csv")
payment = pd.read_csv(out / "buyer_payment_delay_preliminary.csv")
stock = pd.read_csv(out / "monthly_stock_movement_preliminary.csv")
holding = pd.read_csv(out / "holding_gain_readiness.csv")
exceptions = pd.read_csv(out / "amount_reconciliation_review.csv")

purchase_count = int(purchase["TRANSACTION_COUNT"].sum())
purchase_flags = int(purchase["AMOUNT_REVIEW_COUNT"].sum())

sale_count = int(sale["TRANSACTION_COUNT"].sum())
sale_flags = int(sale["AMOUNT_REVIEW_COUNT"].sum())

buyer_grouped_count = int(payment["PAID_TRANSACTION_COUNT"].sum())
payment_count = 286
missing_buyer_code = payment_count - buyer_grouped_count
missing_payment = 28
negative_delay = 1

purchase_qty = stock["PURCHASE_QTY_QTL"].sum()
sale_qty = stock["SALE_QTY_QTL"].sum()
net_movement = stock["NET_MOVEMENT_QTL"].sum()

report = f"""# HarvestIQ – Week 3 Consolidated Measures Report

## Project
Bhavani Turmeric Traders – HarvestIQ

## Reporting period
December 2025 – November 2026

## 1. Executive Summary

Initial preparation and preliminary calculations have been completed for the five client measures. Some measures remain provisional because business confirmations and required input data are unavailable.

## 2. Measure Results

### 2.1 Average Purchase Price
- Purchase records used: {purchase_count}
- Month, variety and grade groups: {len(purchase)}
- Amount review flags: {purchase_flags}
- Output: average_purchase_price_preliminary.csv
- Status: Preliminary calculation; variety and grade standardisation and amount exceptions require review.

### 2.2 Average Sale Price
- Sale records used: {sale_count}
- Buyer-variety groups: {len(sale)}
- Amount review flags: {sale_flags}
- Output: average_sale_price_preliminary.csv
- Status: Preliminary calculation; remaining sale records and classifications require review.

### 2.3 Buyer Payment Delay
- Valid payment records: {payment_count}
- Valid payment records missing buyer code: {missing_buyer_code}
- Missing payment dates: {missing_payment}
- Negative payment delays: {negative_delay}
- Buyer groups: {len(payment)}
- Output: buyer_payment_delay_preliminary.csv
- Status: Preliminary calculation; missing and negative delays require review.

### 2.4 Month-End Stock
- Purchase movement: {purchase_qty:.2f} quintals
- Sale movement: {sale_qty:.2f} quintals
- Net movement: {net_movement:.2f} quintals
- Months covered: {len(stock)}
- Output: monthly_stock_movement_preliminary.csv
- Status: Movement report only. Actual closing stock is not calculated because verified opening stock and adjustments are unavailable.

### 2.5 Holding Gain
- Output: holding_gain_readiness.csv
- Holding cost rule documented: Rs 90 per quintal per month.
- Polishing cost rule documented: Rs 150 per quintal once, where applicable.
- Status: Calculation blocked pending market benchmark data, FIFO inputs and business confirmations.

## 3. Data Quality and Exceptions

- Amount reconciliation review records: {len(exceptions)}
- Purchase amount review flags: {purchase_flags}
- Sale amount review flags: {sale_flags}
- Date parsing: all 2,476 transaction dates parsed using mixed-format handling with ISO dates treated separately.
- Original raw CSV files have not been modified.

## 4. Pending Business Inputs

1. Meaning of Desp transactions.
2. Confirmed Finger and Bulb variety mapping.
3. Confirmed polished and unpolished grade mapping.
4. Verified opening stock and stock adjustments.
5. Erode monthly market benchmark prices.
6. FIFO lot allocation and old-crop stock details.
7. Review of amount reconciliation exceptions and payment-date exceptions.

## 5. Privacy

Buyer identifiers in analytical outputs use PARTY_CODE. Farmer names and mobile numbers are not included in the generated measure reports.

## 6. Output Files

- amount_reconciliation_review.csv
- average_purchase_price_preliminary.csv
- average_sale_price_preliminary.csv
- buyer_payment_delay_preliminary.csv
- monthly_stock_movement_preliminary.csv
- holding_gain_readiness.csv

## 7. Overall Status

Week 3 measure definitions, input mapping, preliminary calculations and readiness documentation have been prepared.

The five measures are not all final. Month-end closing stock and holding gain require additional client inputs. Preliminary price and payment measures require exception review and business validation.

No unconfirmed business assumptions have been treated as approved final results.
"""

path = out / "week3_consolidated_measures_report.md"
path.write_text(report, encoding="utf-8")

print("Week 3 consolidated report created.")
print("Saved:", path)
print("\nSummary:")
print("Purchase records:", purchase_count)
print("Sale records:", sale_count)
print("Valid payment records:", payment_count)
print("Stock months:", len(stock))
print("Amount exceptions:", len(exceptions))
print("\nOpen the Markdown report in VS Code and review it.")
