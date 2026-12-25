
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw" / "monthly"
CLEAN_FILE = BASE_DIR / "data" / "clean" / "transactions_standardized.csv"
REPORT_FILE = BASE_DIR / "data" / "clean" / "quantity_validation_report.csv"

UNIT_FACTORS = {
    "bag": 0.70,
    "bags": 0.70,
    "kg": 0.01,
    "kgs": 0.01,
    "qtl": 1.0,
    "quintal": 1.0,
    "quintals": 1.0
}

raw_frames = []

for file in sorted(RAW_DIR.glob("*.csv")):
    df = pd.read_csv(file)
    df.columns = df.columns.str.strip().str.upper()

    # Match the original file and physical row
    df["SOURCE_FILE"] = file.name
    df["SOURCE_ROW"] = range(2, len(df) + 2)

    raw_frames.append(df)

original = pd.concat(raw_frames, ignore_index=True)
clean = pd.read_csv(CLEAN_FILE)

original["ORIGINAL_QTY"] = pd.to_numeric(
    original["QTY"], errors="coerce"
)

original["ORIGINAL_UNIT"] = (
    original["UNIT"].astype(str).str.strip().str.casefold()
)

original["EXPECTED_QTY_QTL"] = (
    original["ORIGINAL_QTY"]
    * original["ORIGINAL_UNIT"].map(UNIT_FACTORS)
)

clean["QTY"] = pd.to_numeric(clean["QTY"], errors="coerce")

keys = ["SOURCE_FILE", "SOURCE_ROW"]

result = original[
    keys + ["TXN_NO", "ORIGINAL_QTY", "ORIGINAL_UNIT", "EXPECTED_QTY_QTL"]
].merge(
    clean[keys + ["TXN_NO", "QTY", "UNIT"]].rename(
        columns={
            "TXN_NO": "CLEAN_TXN_NO",
            "QTY": "CLEAN_QTY_QTL",
            "UNIT": "CLEAN_UNIT"
        }
    ),
    on=keys,
    how="outer",
    indicator=True
)

result["STATUS"] = "PASS"

result.loc[
    result["_merge"] == "left_only", "STATUS"
] = "MISSING_CLEAN_ROW"

result.loc[
    result["_merge"] == "right_only", "STATUS"
] = "EXTRA_CLEAN_ROW"

matched = result["_merge"] == "both"

result.loc[
    matched & result["ORIGINAL_UNIT"].map(UNIT_FACTORS).isna(),
    "STATUS"
] = "UNKNOWN_UNIT"

result.loc[
    matched & result["CLEAN_UNIT"].astype(str).str.casefold().ne("qtl"),
    "STATUS"
] = "OUTPUT_UNIT_NOT_QTL"

result.loc[
    matched
    & result["EXPECTED_QTY_QTL"].notna()
    & result["CLEAN_QTY_QTL"].notna()
    & (
        (result["EXPECTED_QTY_QTL"] - result["CLEAN_QTY_QTL"]).abs()
        > 0.0001
    ),
    "STATUS"
] = "QUANTITY_MISMATCH"

result.loc[
    matched
    & result["TXN_NO"].astype(str).ne(result["CLEAN_TXN_NO"].astype(str)),
    "STATUS"
] = "TRANSACTION_NUMBER_MISMATCH"

result = result.drop(columns=["_merge"])

result.to_csv(REPORT_FILE, index=False)

print("Original rows:", len(original))
print("Clean rows:", len(clean))
print("\nValidation results:")
print(result["STATUS"].value_counts().to_string())
print("\nReport saved:", REPORT_FILE.name)
