import pandas as pd
from pathlib import Path

reports = Path("reports")
results = []

for n in range(1, 26):
    manual_path = reports / f"batch_{n}_manual_review.csv"
    exception_path = reports / f"batch_{n}_amount_exceptions.csv"

    if not manual_path.exists() or not exception_path.exists():
        print(f"Missing file for Batch {n}")
        continue

    d = pd.read_csv(manual_path)
    e = pd.read_csv(exception_path)

    market = d["market_flag"].fillna("").astype(str).str.strip().ne("")
    duplicate = d["duplicate_flag"].fillna("").astype(str).str.strip().ne("")
    amount = d["amount_flag"].fillna("").astype(str).str.strip().ne("")

    exception_ids = set(e["source_row_id"])
    exception = d["source_row_id"].isin(exception_ids)

    results.append({
        "batch": n,
        "total_records": len(d),
        "missing_market": int(market.sum()),
        "duplicate_candidates": int(duplicate.sum()),
        "amount_flags": int(amount.sum()),
        "amount_exceptions": int(exception.sum()),
        "exceptions_missing_market": int((exception & market).sum()),
        "exceptions_duplicate_flagged": int((exception & duplicate).sum())
    })

summary = pd.DataFrame(results)
output = reports / "week2_overall_batch_summary_verified.csv"
summary.to_csv(output, index=False)

print(summary.to_string(index=False))
print("\nTotal records:", summary["total_records"].sum())
print("Batches verified:", len(summary))
print("Saved:", output)
