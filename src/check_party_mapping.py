
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
REPORT = BASE_DIR / "data" / "clean" / "anonymization_validation_report.csv"

df = pd.read_csv(REPORT)

inconsistent = df[
    df["STATUS"] == "INCONSISTENT_ANONYMOUS_CODE"
]

mapping = (
    inconsistent.groupby("PARTY_CODE_ORIGINAL")
    ["PARTY_CODE_ANONYMOUS"]
    .agg(lambda x: sorted(x.dropna().astype(str).unique()))
    .reset_index()
)

mapping["NUMBER_OF_ANONYMOUS_CODES"] = mapping[
    "PARTY_CODE_ANONYMOUS"
].apply(len)

print("Number of inconsistent original party codes:", len(mapping))
print("\nFirst 20 mappings:")
print(mapping.head(20).to_string(index=False))

output = BASE_DIR / "data" / "clean" / "party_mapping_issues.csv"
mapping.to_csv(output, index=False)

print("\nReport saved:", output.name)
