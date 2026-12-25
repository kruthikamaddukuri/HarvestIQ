import pandas as pd
from pathlib import Path

total = 0
completed = 0
pending = 0

for n in range(1, 26):
    path = Path(f"reports/batch_{n}_manual_review.csv")
    if not path.exists():
        print(f"Batch {n}: FILE MISSING")
        continue

    d = pd.read_csv(path).fillna("")
    total += len(d)

    decisions = d["review_decision"].astype(str).str.strip()
    done = decisions.ne("").sum()
    completed += done
    pending += len(d) - done

    print(f"Batch {n}: {done}/{len(d)} decisions entered")

print("\nTOTAL RECORDS:", total)
print("DECISIONS ENTERED:", completed)
print("PENDING:", pending)
