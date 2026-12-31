import pandas as pd
from pathlib import Path

items = [
    ["Erode monthly market benchmark", "NOT AVAILABLE", "Required for purchase-month benchmark value"],
    ["Verified purchase and sale classification", "PARTIAL", "Desp meaning pending client confirmation"],
    ["FIFO lot allocation", "PENDING", "Requires confirmed transaction classification and quantities"],
    ["Finger/Bulb classification", "PENDING", "Variety labels need business confirmation"],
    ["Polished/Unpolished classification", "PENDING", "Grade mapping needs confirmation"],
    ["Opening and old-crop stock details", "NOT AVAILABLE", "Required for complete stock and holding analysis"],
    ["Holding cost", "DEFINED", "Rs 90 per quintal per month"],
    ["Polishing cost", "DEFINED", "Rs 150 per quintal once, where applicable"],
]

report = pd.DataFrame(
    items,
    columns=["INPUT", "STATUS", "DETAILS"]
)

out = Path("outputs/measures")
out.mkdir(parents=True, exist_ok=True)

report.to_csv(out / "holding_gain_readiness.csv", index=False)

print("Holding Gain readiness report created.")
print("Saved: outputs/measures/holding_gain_readiness.csv")
print("\n")
print(report.to_string(index=False))
print("\nFINAL STATUS: CALCULATION BLOCKED - REQUIRED INPUTS PENDING")
