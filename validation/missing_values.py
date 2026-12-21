
from pathlib import Path
import pandas as pd


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "validation"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# Fields where missing values must be reviewed.
# Optional fields are reported but do not automatically fail.
REQUIRED_COLUMNS = [
    "TXN_NO",
    "TXN_DATE",
    "TYPE",
    "VARIETY",
    "GRADE",
    "QTY",
    "UNIT",
    "RATE",
    "AMOUNT"
]

OPTIONAL_COLUMNS = [
    "PARTY_CODE",
    "PARTY_NAME",
    "MOBILE",
    "VILLAGE",
    "CROP_YEAR",
    "CURCUMIN",
    "MARKET",
    "PAY_DATE",
    "REMARKS"
]


def read_input_file(file_path):
    """Read CSV or Excel input file."""

    if file_path.suffix.lower() == ".csv":
        return pd.read_csv(file_path)

    elif file_path.suffix.lower() in [".xlsx", ".xls"]:
        return pd.read_excel(file_path, sheet_name=0)

    else:
        raise ValueError("Unsupported file format")


def check_missing_values(file_path):
    """Check missing and blank values in every column."""

    try:
        df = read_input_file(file_path)

        results = []
        total_rows = len(df)

        for column in df.columns:

            null_count = int(df[column].isna().sum())

            blank_mask = (
                df[column]
                .astype("string")
                .str.strip()
                .eq("")
                .fillna(False)
            )

            blank_count = int(blank_mask.sum())
            missing_count = null_count + blank_count

            missing_percentage = (
                round((missing_count / total_rows) * 100, 2)
                if total_rows > 0 else 0.0
            )

            missing_mask = df[column].isna() | blank_mask

            affected_rows = [
                int(index) + 2
                for index in df.index[missing_mask]
            ]

            if column in REQUIRED_COLUMNS:

                if missing_count > 0:
                    status = "FAIL"
                    message = "Required field has missing values"
                else:
                    status = "PASS"
                    message = "Required field is complete"

            elif column in OPTIONAL_COLUMNS:

                status = "REVIEW" if missing_count > 0 else "PASS"

                message = (
                    "Optional field has missing values; review if applicable"
                    if missing_count > 0
                    else "No missing values found"
                )

            else:

                status = "REVIEW"
                message = "Column is not classified in validation rules"

            results.append({
                "file_name": file_path.name,
                "column_name": str(column),
                "total_rows": total_rows,
                "null_count": null_count,
                "blank_count": blank_count,
                "missing_count": missing_count,
                "missing_percentage": missing_percentage,
                "affected_rows": ", ".join(map(str, affected_rows)),
                "status": status,
                "message": message
            })

        return results

    except Exception as error:

        return [{
            "file_name": file_path.name,
            "column_name": "FILE",
            "total_rows": 0,
            "null_count": 0,
            "blank_count": 0,
            "missing_count": 0,
            "missing_percentage": 0.0,
            "affected_rows": "",
            "status": "ERROR",
            "message": str(error)
        }]


def main():

    print("HARVESTIQ - MISSING VALUES VALIDATION")
    print("=" * 45)

    input_files = sorted([
        file for file in DATA_DIR.iterdir()
        if file.is_file()
        and file.suffix.lower() in [".csv", ".xlsx", ".xls"]
        and not file.name.startswith("~$")
    ])

    all_results = []

    print("Input files found:", len(input_files))

    if not input_files:

        print("No input files found in data folder.")

    else:

        for file_path in input_files:

            print("\nChecking file:", file_path.name)

            results = check_missing_values(file_path)
            all_results.extend(results)

            for result in results:

                print(
                    result["column_name"],
                    "| Missing:", result["missing_count"],
                    "| Percentage:", str(result["missing_percentage"]) + "%",
                    "| Status:", result["status"]
                )

    report = pd.DataFrame(all_results)

    report_path = OUTPUT_DIR / "missing_values_report.csv"

    report.to_csv(report_path, index=False)

    print("\n" + "=" * 45)
    print("MISSING VALUES VALIDATION COMPLETED")
    print("Report saved at:")
    print(report_path)


if __name__ == "__main__":
    main()
