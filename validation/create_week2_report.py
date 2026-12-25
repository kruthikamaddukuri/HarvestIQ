import pandas as pd
from pathlib import Path

d = pd.read_csv("reports/week2_overall_batch_summary_verified.csv")

report = f"""# HarvestIQ – Week 2 Data Validation Report

## 1. Processing Summary
- Total records reviewed: {d['total_records'].sum()}
- Total batches: {len(d)}
- Batch preparation: Complete

## 2. Validation Findings
- Missing MARKET flags: {d['missing_market'].sum()}
- Duplicate candidates: {d['duplicate_candidates'].sum()}
- Amount flags: {d['amount_flags'].sum()}
- Amount-factor exceptions: {d['amount_exceptions'].sum()}
- Amount exceptions also missing MARKET: {d['exceptions_missing_market'].sum()}
- Amount exceptions also duplicate-flagged: {d['exceptions_duplicate_flagged'].sum()}

## 3. Important Notes
- These are validation flags and require manual/business review.
- No records have been automatically excluded.
- No source transaction values have been changed.
- Amount calculations require confirmation of business rules and unit conversion factors.
- Missing MARKET and duplicate candidates require verification.

## 4. Current Status
All 2,476 records have been prepared across 25 batches.
Final classification remains pending business-rule confirmation and review decisions.

## 5. Next Steps
1. Obtain clarification on amount calculation and unit conversions.
2. Verify missing MARKET values and duplicate candidates.
3. Confirm standard formats for TYPE, VARIETY, GRADE and dates.
4. Complete row-level decisions with documented reasons.
5. Reconcile final totals to 2,476 records.
"""

Path("reports/week2_validation_report.md").write_text(report, encoding="utf-8")
print("Report created: reports/week2_validation_report.md")
