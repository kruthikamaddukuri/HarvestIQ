
from pathlib import Path
import pandas as pd


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "validation"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def read_input_file(file_path):
    """Read CSV or Excel file."""

    if file_path.suffix.lower() == ".csv":
        return pd.read_csv(file_path)

    return pd.read_excel(file_path)


def check_missing_values(file_path):
    """Check missing values in every column."""

    try:
        df = read_input_file(file_path)

        results = []

        for column in df.columns:

            missing_count = int(df[column].isna().sum())

            total_rows = len(df)

            if total_rows > 0:
                missing_percentage = round(
                    (missing_count / total_rows) * 100, 2
                )
            else:
                missing_percentage = 0.0

            if missing_count == 0:
                status = "PASS"
            else:
                status = "MISSING_VALUES_FOUND"

            results.append({
                "file_name": file_path.name,
                "column_name": str(column),
                "total_rows": total_rows,
                "missing_count": missing_count,
                "missing_percentage": missing_percentage,
                "status": status
            })

        return results

    except Exception as error:

        return [{
            "file_name": file_path.name,
            "column_name": "FILE",
            "total_rows": 0,
            "missing_count": 0,
            "missing_percentage": 0.0,
            "status": "READ_ERROR",
            "error": str(error)
        }]


def main():

    print("HARVESTIQ - MISSING VALUES VALIDATION")
    print("=" * 45)

    input_files = [
        file for file in DATA_DIR.iterdir()
        if file.is_file()
        and file.suffix.lower() in [".csv", ".xlsx", ".xls"]
        and not file.name.startswith("~$")
    ]

    all_results = []

    print("Input files found:", len(input_files))

    if not input_files:
        print("No input files found in data folder.")
        print("Missing values validation will run when approved files are available.")

    else:

        for file_path in input_files:

            print("\nChecking file:", file_path.name)

            results = check_missing_values(file_path)

            all_results.extend(results)

            for result in results:

                print(
                    result["column_name"],
                    "| Missing:",
                    result["missing_count"],
                    "| Percentage:",
                    result["missing_percentage"],
                    "% | Status:",
                    result["status"]
                )

    report = pd.DataFrame(
        all_results,
        columns=[
            "file_name",
            "column_name",
            "total_rows",
            "missing_count",
            "missing_percentage",
            "status",
            "error"
        ]
    )

    report_path = OUTPUT_DIR / "missing_values_report.csv"

    report.to_csv(report_path, index=False)

    print("\nMissing values report saved at:")
    print(report_path)

    print("\nMissing values validation completed.")


if __name__ == "__main__":
    main()
