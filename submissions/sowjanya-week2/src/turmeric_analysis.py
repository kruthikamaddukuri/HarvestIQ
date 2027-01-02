from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = BASE_DIR / "data" / "processed" / "cleaned_transactions.csv"
REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(exist_ok=True)

df = pd.read_csv(INPUT_FILE)

# Convert analysis columns
df["TXN_DATE"] = pd.to_datetime(df["TXN_DATE"], errors="coerce")
df["QTY"] = pd.to_numeric(df["QTY"], errors="coerce")
df["RATE"] = pd.to_numeric(df["RATE"], errors="coerce")
df["AMOUNT"] = pd.to_numeric(df["AMOUNT"], errors="coerce")

# Remove rows missing essential analysis values
analysis_df = df.dropna(
    subset=["TXN_DATE", "QTY", "RATE", "AMOUNT"]
).copy()

# Monthly transaction analysis
analysis_df["MONTH"] = (
    analysis_df["TXN_DATE"].dt.to_period("M").astype(str)
)

monthly = analysis_df.groupby("MONTH").agg(
    TOTAL_QUANTITY=("QTY", "sum"),
    TOTAL_AMOUNT=("AMOUNT", "sum"),
    TRANSACTION_COUNT=("AMOUNT", "count"),
).reset_index()

monthly["WEIGHTED_AVERAGE_RATE"] = (
    monthly["TOTAL_AMOUNT"] / monthly["TOTAL_QUANTITY"]
)

monthly.to_csv(
    REPORT_DIR / "monthly_analysis.csv",
    index=False
)

# Variety-wise analysis, if available
if "VARIETY" in analysis_df.columns:
    variety = analysis_df.groupby("VARIETY").agg(
        TOTAL_QUANTITY=("QTY", "sum"),
        TOTAL_AMOUNT=("AMOUNT", "sum")
    ).reset_index()

    variety["WEIGHTED_AVERAGE_RATE"] = (
        variety["TOTAL_AMOUNT"] / variety["TOTAL_QUANTITY"]
    )

    variety.to_csv(
        REPORT_DIR / "variety_analysis.csv",
        index=False
    )

print("MONTHLY TURMERIC ANALYSIS")
print(monthly.to_string(index=False))
print("\nTotal transactions:", len(analysis_df))
print("SUCCESS: Analysis completed.")