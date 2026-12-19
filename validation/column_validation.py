
from pathlib import Path
import pandas as pd


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "validation"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# Expected columns based on the project design.
# Confirm these against the client's approved source file before final use.
EXPECTED_COLUMNS = [
    "TXN_DATE",
    "TYPE",
    "PARTY_NAME",
    "MOBILE",
    "VARIETY",
    "GRADE",
    "QTY",
    "UNIT",
    "RATE",
    "CROP_YEAR",
    "CURCUMIN"
]


def validate_columns(file_path):
    """Check expected columns in one input file."""

    try:
        if file_path.suffix.lower() == ".csv":
            df = pd.read_csv(file_path, nrows=0)
        else:
            df = pd.read_excel(file_path, nrows=0)

        actual_columns = list(df.columns)

        missing_columns = [
            column for column in EXPECTED_COLUMNS
            if column not in actual_columns
        ]

        extra_columns = [
            column for column in actual_columns
            if column not in EXPECTED_COLUMNS
        ]

        results = []

        for column in EXPECTED_COLUMNS:
            if column in actual_columns:
                status = "PRESENT"
                message = "Expected column found"
            else:
                status = "MISSING"
                message = "Expected column not found"

            results.append({
                "file_name": file_path.name,
                "column_name": column,
                "status": status,
                "message": message
            })

        for column in extra_columns:
            results.append({
                "file_name": file_path.name,
                "column_name": column,
                "status": "EXTRA",
                "message": "Column not listed in expected schema"
            })

        return results

    except Exception as error:
        return [{
            "file_name": file_path.name,
            "column_name": "FILE",
            "status": "ERROR",
            "message": str(error)
        }]


def main():

    print("HARVESTIQ - COLUMN VALIDATION")
    print("=" * 35)

    input_files = [
        file for file in DATA_DIR.iterdir()
        if file.is_file()
        and file.suffix.lower() in [".csv", ".xlsx", ".xls"]
        and not file.name.startswith("~$")
    ]

    all_results = []

    if not input_files:
        print("No input files found in data folder.")
        print("Column validation will run when approved files are available.")

    else:
        for file_path in input_files:

            print("\nChecking file:", file_path.name)

            results = validate_columns(file_path)
            all_results.extend(results)

            for result in results:
                print(
                    result["column_name"],
                    ":", result["status"],
                    "-", result["message"]
                )

    report = pd.DataFrame(
        all_results,
        columns=[
            "file_name",
            "column_name",
            "status",
            "message"
        ]
    )

    report_path = OUTPUT_DIR / "column_validation_report.csv"

    report.to_csv(report_path, index=False)

    print("\nColumn validation report saved at:")
    print(report_path)


if __name__ == "__main__":
    main()
