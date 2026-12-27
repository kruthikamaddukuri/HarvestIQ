import duckdb
import pandas as pd
from pathlib import Path

DB = "data/harvestiq.duckdb"
OUT = "data/processed/cleaned_transactions.csv"

con = duckdb.connect(DB, read_only=True)
df = con.execute("SELECT * FROM raw_transactions").fetchdf()
con.close()

# Standardize transaction types
type_map = {
    "PUR": "PURCHASE",
    "PURCHASE": "PURCHASE",
    "KHARID": "PURCHASE",
    "SALE": "SALE",
    "DESP": "DISPATCH"
}
df["TYPE_CLEAN"] = df["TYPE"].str.strip().str.upper().map(type_map).fillna("REVIEW")

# Standardize dates
df["TXN_DATE_CLEAN"] = pd.to_datetime(
    df["TXN_DATE"].astype(str).str.strip(),
    format="mixed",
    dayfirst=True,
    errors="coerce"
)

# Standardize varieties
variety_map = {
    "FINGER": "FINGER",
    "FNGR": "FINGER",
    "BULB": "BULB",
    "GATTA": "GATTA",
    "KIZHANGU": "KIZHANGU",
    "ROOT": "ROOT",
    "VIRAL": "VIRAL"
}
df["VARIETY_CLEAN"] = (
    df["VARIETY"].fillna("").str.strip().str.upper().map(variety_map)
    .fillna("REVIEW")
)

# Client rule: mixed finger/bulb lots are treated as Bulb
mixed = df["REMARKS"].fillna("").str.contains(
    "mixed finger bulb", case=False
)
df.loc[mixed, "VARIETY_CLEAN"] = "BULB"

# Clean numeric fields
for col in ["QTY", "RATE", "AMOUNT"]:
    df[col + "_NUM"] = pd.to_numeric(
        df[col].astype(str).str.replace(",", "", regex=False),
        errors="coerce"
    )

# Standardize units; do not assume bag weight
df["UNIT_CLEAN"] = df["UNIT"].fillna("").str.strip().str.upper()
df["QTY_QTL"] = pd.NA
df.loc[df["UNIT_CLEAN"] == "QTL", "QTY_QTL"] = df["QTY_NUM"]
df.loc[df["UNIT_CLEAN"] == "KG", "QTY_QTL"] = (
    df.loc[df["UNIT_CLEAN"] == "KG", "QTY_NUM"] / 100
)

# Keep original columns and add cleaned columns
df.to_csv(OUT, index=False)

print("TRANSACTION CLEANING COMPLETE")
print("Total records:", len(df))
print("\nTransaction categories:")
print(df["TYPE_CLEAN"].value_counts(dropna=False).to_string())
print("\nStandardized varieties:")
print(df["VARIETY_CLEAN"].value_counts(dropna=False).to_string())
print("\nUnits:")
print(df["UNIT_CLEAN"].value_counts(dropna=False).to_string())
print("\nInvalid dates:", df["TXN_DATE_CLEAN"].isna().sum())
print("Invalid quantities:", df["QTY_NUM"].isna().sum())
print("Records needing review:", (df["TYPE_CLEAN"] == "REVIEW").sum())
print("\nSaved:", OUT)
print("Note: Bags are not converted because bag weight is unconfirmed.")
