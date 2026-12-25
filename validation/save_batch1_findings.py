from pathlib import Path

report = """# Batch 1 – Review Findings

Total records: 100

## Missing MARKET
20 records flagged. Business/source verification required.

## Duplicate candidates
9 records flagged.
- BT10041: rows 7 and 42 – matching displayed details.
- BT10137: rows 26 and 57 – different quantities.
- BT10036: rows 67 and 75 – different quantities.
Further source verification required.

## Amount exceptions
16 records flagged for unusual observed factors.
Factors include approximately 1.1, 7, 10, 100 and 1000.
These are not confirmed errors. Amount formula and unit conversion rules require client confirmation.

## Decision
No records automatically excluded or corrected.
All final classifications remain pending.
"""

Path("reports/batch_1_findings.md").write_text(report, encoding="utf-8")
print("Batch 1 findings saved.")
