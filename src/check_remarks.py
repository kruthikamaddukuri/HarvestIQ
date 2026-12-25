
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "raw" / "monthly"
RESTRICTED_DIR = BASE_DIR / "data" / "restricted"

RESTRICTED_DIR.mkdir(parents=True, exist_ok=True)

REPORT_FILE = RESTRICTED_DIR / "remarks_review_report_INTERNAL.csv"

def classify_remark(value):
    if pd.isna(value) or str(value).strip() == "":
        return "EMPTY"

    remark = str(value).strip().casefold()

    approved_remarks = [
        "curcumin 3.1",
        "curcumin 4.2",
        "moisture",
        "old stock 2024",
        "mixed finger bulb"
    ]

    if remark in approved_remarks:
        return "RETAIN_BUSINESS_INFORMATION"

    return "REVIEW_MANUALLY"


monthly_files = sorted(RAW_DIR.glob("*.csv"))

if not monthly_files:
    raise FileNotFoundError(
        f"No monthly CSV files found in: {RAW_DIR}"
    )

all_reports = []

for file in monthly_files:
    df = pd.read_csv(file)

    if "REMARKS" not in df.columns:
        raise ValueError(
            f"REMARKS column missing in file: {file.name}"
        )

    if "TXN_NO" not in df.columns:
        raise ValueError(
            f"TXN_NO column missing in file: {file.name}"
        )

    report = pd.DataFrame({
        "TXN_NO": df["TXN_NO"],
        "SOURCE_FILE": file.name,
        "SOURCE_ROW": range(2, len(df) + 2),
        "REMARKS": df["REMARKS"]
    })

    report["REMARKS_STATUS"] = (
        report["REMARKS"].apply(classify_remark)
    )

    all_reports.append(report)

final_report = pd.concat(all_reports, ignore_index=True)

final_report.to_csv(REPORT_FILE, index=False)

print("Monthly files processed:", len(monthly_files))
print("Total rows reviewed:", len(final_report))
print("\nRemarks classification:")
print(
    final_report["REMARKS_STATUS"]
    .value_counts()
    .to_string()
)

print("\nInternal report saved:", REPORT_FILE)
