import pandas as pd
from pathlib import Path

frames = []

for n in range(1, 26):
    path = Path(f"reports/batch_{n}_amount_exceptions.csv")
    if path.exists():
        d = pd.read_csv(path)
        d["batch_number"] = n
        frames.append(d)

if frames:
    result = pd.concat(frames, ignore_index=True)
    output = Path("reports/week2_all_amount_exceptions.csv")
    result.to_csv(output, index=False)
    print("Total amount exceptions:", len(result))
    print("Saved:", output.resolve())
else:
    print("No batch amount exception files found.")
