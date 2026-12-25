import pandas as pd
import duckdb
from pathlib import Path

frames = []

for n in range(1, 26):
    path = Path(f"reports/batch_{n}_manual_review.csv")
    if not path.exists():
        continue

    d = pd.read_csv(path)
    d = d[d["duplicate_flag"].notna()].copy()
    if not d.empty:
        frames.append(d)

all_duplicates = pd.concat(frames, ignore_index=True)

con = duckdb.connect("data/harvestiq.duckdb", read_only=True)
ids = all_duplicates["source_row_id"].astype(int).tolist()

if ids:
    query = """
        SELECT rowid AS source_row_id, TXN_NO
        FROM raw_transactions
        WHERE rowid IN (SELECT * FROM UNNEST(?))
    """
    original = con.execute(query, [ids]).df()
    all_duplicates = all_duplicates.merge(original, on="source_row_id", how="left")

con.close()

output = Path("reports/week2_all_duplicate_candidates.csv")
all_duplicates.to_csv(output, index=False)

print("Total duplicate candidates:", len(all_duplicates))
print("Saved:", output)
print("\nRepeated transaction numbers:")
print(all_duplicates[all_duplicates.duplicated("TXN_NO", keep=False)]
      [["source_row_id", "TXN_NO", "TXN_DATE", "QTY", "UNIT", "AMOUNT"]]
      .sort_values("TXN_NO").to_string(index=False))
