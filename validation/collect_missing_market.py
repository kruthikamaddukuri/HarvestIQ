import pandas as pd
from pathlib import Path

frames = []

for n in range(1, 26):
    path = Path(f"reports/batch_{n}_manual_review.csv")
    if path.exists():
        d = pd.read_csv(path)
        frames.append(d[d["market_flag"].notna()])

result = pd.concat(frames, ignore_index=True)
output = Path("reports/week2_all_missing_market.csv")
result.to_csv(output, index=False)

print("Missing MARKET records:", len(result))
print("Saved:", output)
