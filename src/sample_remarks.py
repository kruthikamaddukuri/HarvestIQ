
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

REPORT_FILE = BASE_DIR / "data" / "clean" / "remarks_review_report.csv"
OUTPUT_FILE = BASE_DIR / "data" / "clean" / "unique_remarks_summary.csv"

df = pd.read_csv(REPORT_FILE)

review = df[
    df["REMARKS_STATUS"] == "REVIEW_MANUALLY"
].copy()

review["REMARKS"] = review["REMARKS"].astype(str).str.strip()

summary = (
    review.groupby("REMARKS")
    .size()
    .reset_index(name="FREQUENCY")
    .sort_values("FREQUENCY", ascending=False)
)

summary.to_csv(OUTPUT_FILE, index=False)

print("Total remarks:", len(review))
print("Unique remarks:", len(summary))
print("\nAll unique remarks:\n")
print(summary.to_string(index=False))

print("\nSaved:", OUTPUT_FILE.name)
