
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw" / "monthly"
CLEAN_FILE = BASE_DIR / "data" / "clean" / "transactions_standardized.csv"
REPORT_FILE = BASE_DIR / "data" / "clean" / "anonymization_validation_report.csv"

def party_role(value):
    value = str(value).strip().casefold()

    if value in ["purchase", "kharid", "pur"]:
        return "F"
    if value in ["sale", "desp", "sale"]:
        return "B"

    raise ValueError(f"Unknown transaction type: {value}")

frames = []

for file in sorted(RAW_DIR.glob("*.csv")):
    df = pd.read_csv(file)
    df.columns = df.columns.str.strip().str.upper()

    df["SOURCE_FILE"] = file.name
    df["SOURCE_ROW"] = range(2, len(df) + 2)
    df["ROLE"] = df["TYPE"].apply(party_role)

    frames.append(df)

original = pd.concat(frames, ignore_index=True)
clean = pd.read_csv(CLEAN_FILE)

check = original[
    ["SOURCE_FILE", "SOURCE_ROW", "PARTY_CODE", "ROLE"]
].merge(
    clean[
        ["SOURCE_FILE", "SOURCE_ROW", "PARTY_CODE"]
    ],
    on=["SOURCE_FILE", "SOURCE_ROW"],
    how="outer",
    suffixes=("_ORIGINAL", "_ANONYMOUS"),
    indicator=True
)

check["STATUS"] = "PASS"

check.loc[
    check["_merge"] == "left_only", "STATUS"
] = "MISSING_CLEAN_ROW"

check.loc[
    check["_merge"] == "right_only", "STATUS"
] = "EXTRA_CLEAN_ROW"

matched = check["_merge"] == "both"

original_code = check["PARTY_CODE_ORIGINAL"].astype("string").str.strip()
anonymous_code = check["PARTY_CODE_ANONYMOUS"].astype("string").str.strip()

missing_original = original_code.isna() | original_code.eq("")
missing_anonymous = anonymous_code.isna() | anonymous_code.eq("")

check.loc[
    matched & missing_original,
    "STATUS"
] = "MISSING_ORIGINAL_PARTY_CODE"

check.loc[
    matched & ~missing_original & missing_anonymous,
    "STATUS"
] = "MISSING_ANONYMOUS_CODE"

valid = matched & ~missing_original & ~missing_anonymous

mapping_counts = (
    check.loc[valid]
    .groupby(["ROLE", "PARTY_CODE_ORIGINAL"])["PARTY_CODE_ANONYMOUS"]
    .nunique()
)

inconsistent = mapping_counts[mapping_counts > 1].index

for role, original_code in inconsistent:
    mask = (
        valid
        & check["ROLE"].eq(role)
        & check["PARTY_CODE_ORIGINAL"].eq(original_code)
    )
    check.loc[mask, "STATUS"] = "INCONSISTENT_ANONYMOUS_CODE"

check.drop(columns=["_merge"]).to_csv(REPORT_FILE, index=False)

print("Original rows:", len(original))
print("Clean rows:", len(clean))
print("\nAnonymization validation:")
print(check["STATUS"].value_counts().to_string())
print("\nReport saved:", REPORT_FILE.name)
