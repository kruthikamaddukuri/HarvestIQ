from pathlib import Path
import pandas as pd

# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
REPORT_DIR = BASE_DIR / "reports"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)


def main():
    files = sorted(RAW_DIR.glob("*.csv"))

    if not files:
        raise FileNotFoundError("No monthly CSV files found in data/raw")

    monthly_data = []

    # Load monthly files
    for file in files:
        df = pd.read_csv(file)
        df.columns = df.columns.str.strip().str.upper()
        df["SOURCE_FILE"] = file.name
        monthly_data.append(df)

    data = pd.concat(monthly_data, ignore_index=True)

    print("Total monthly files:", len(files))
    print("Total original rows:", len(data))

    # Check important columns
    required_columns = [
        "TXN_DATE", "QTY", "RATE", "AMOUNT"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # Count missing values
    missing_report = data.isnull().sum().reset_index()
    missing_report.columns = ["Column", "Missing_Count"]

    # Identify exact duplicate rows
    duplicate_count = int(
        data.drop(columns=["SOURCE_FILE"])
        .duplicated()
        .sum()
    )

    data = data.drop_duplicates(
        subset=data.columns.drop("SOURCE_FILE").tolist()
    ).copy()

    # Convert numeric columns
    numeric_columns = ["QTY", "RATE", "AMOUNT"]

    for col in numeric_columns:
        data[col] = pd.to_numeric(
            data[col], errors="coerce"
        )

    # Validate transaction dates
    data["TXN_DATE"] = pd.to_datetime(
        data["TXN_DATE"],
        dayfirst=True,
        errors="coerce"
    )

    invalid_dates = int(data["TXN_DATE"].isna().sum())

    # Count invalid numeric values
    invalid_numeric = {
        col: int(data[col].isna().sum())
        for col in numeric_columns
    }

    # Check negative or zero quantities
    invalid_quantities = int(
        (data["QTY"] <= 0).sum()
    )

    # Check negative rates and amounts
    invalid_rates = int(
        (data["RATE"] < 0).sum()
    )

    invalid_amounts = int(
        (data["AMOUNT"] < 0).sum()
    )

    # Check amount against quantity multiplied by rate.
    # These are flags for review, not automatic corrections.
    valid_amount_rows = data[
        ["QTY", "RATE", "AMOUNT"]
    ].notna().all(axis=1)

    expected_amount = data["QTY"] * data["RATE"]

    amount_mismatch = int(
        (
            valid_amount_rows
            & (
                (data["AMOUNT"] - expected_amount).abs()
                > expected_amount.abs().clip(lower=1) * 0.01
            )
        ).sum()
    )

    # Remove direct personal and transaction identifiers
    private_columns = [
        "PARTY_NAME",
        "MOBILE",
        "VILLAGE",
        "REMARKS",
        "PARTY_CODE",
        "TXN_NO",
        "SOURCE_FILE"
    ]

    cleaned_data = data.drop(
        columns=private_columns,
        errors="ignore"
    )

    # Save cleaned dataset
    cleaned_data.to_csv(
        PROCESSED_DIR / "cleaned_transactions.csv",
        index=False
    )

    # Save data quality report
    missing_report.to_csv(
        REPORT_DIR / "missing_values_report.csv",
        index=False
    )

    quality_summary = pd.DataFrame({
        "Metric": [
            "Monthly files loaded",
            "Original rows",
            "Duplicate rows removed",
            "Rows after duplicate removal",
            "Invalid transaction dates",
            "Invalid quantities",
            "Invalid rates",
            "Invalid amounts",
            "Amount mismatch flags"
        ],
        "Value": [
            len(files),
            sum(len(df) for df in monthly_data),
            duplicate_count,
            len(data),
            invalid_dates,
            invalid_quantities,
            invalid_rates,
            invalid_amounts,
            amount_mismatch
        ]
    })

    quality_summary.to_csv(
        REPORT_DIR / "data_quality_summary.csv",
        index=False
    )

    print("\nDATA CLEANING SUMMARY")
    print("---------------------")
    print(quality_summary.to_string(index=False))

    print("\nInvalid numeric values:")
    for col, count in invalid_numeric.items():
        print(f"{col}: {count}")

    print("\nCleaned rows:", len(cleaned_data))
    print("Personal information excluded from output.")
    print("SUCCESS: Data cleaning completed.")


if __name__ == "__main__":
    main()