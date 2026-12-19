
from pathlib import Path
import pandas as pd


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "validation"

# Create output folder if it does not exist
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def find_input_files():
    """Find all CSV and Excel files in the data folder."""

    supported_extensions = [".csv", ".xlsx", ".xls"]

    input_files = []

    for file_path in DATA_DIR.iterdir():
        if (
            file_path.is_file()
            and file_path.suffix.lower() in supported_extensions
            and not file_path.name.startswith("~$")
        ):
            input_files.append(file_path)

    return sorted(input_files)


def get_file_info(file_path):
    """Read a file and return its basic information."""

    try:
        if file_path.suffix.lower() == ".csv":
            df = pd.read_csv(file_path)
        else:
            df = pd.read_excel(file_path)

        return {
            "file_name": file_path.name,
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "column_names": ", ".join(map(str, df.columns)),
            "status": "read_successfully",
            "error": ""
        }

    except Exception as error:
        return {
            "file_name": file_path.name,
            "total_rows": 0,
            "total_columns": 0,
            "column_names": "",
            "status": "read_failed",
            "error": str(error)
        }


def main():

    print("HARVESTIQ - DATA VALIDATION")
    print("=" * 35)

    print("Project folder:", PROJECT_ROOT)
    print("Data folder:", DATA_DIR)
    print("Output folder:", OUTPUT_DIR)

    # Find input files
    input_files = find_input_files()

    print("\nInput files found:", len(input_files))

    # Collect file information
    file_summary = []

    if not input_files:
        print("No CSV or Excel files found in the data folder.")

    else:
        for file_path in input_files:

            file_info = get_file_info(file_path)
            file_summary.append(file_info)

            print("\nFile:", file_info["file_name"])
            print("Rows:", file_info["total_rows"])
            print("Columns:", file_info["total_columns"])
            print("Status:", file_info["status"])

            if file_info["error"]:
                print("Error:", file_info["error"])

    # Create summary DataFrame
    summary_df = pd.DataFrame(
        file_summary,
        columns=[
            "file_name",
            "total_rows",
            "total_columns",
            "column_names",
            "status",
            "error"
        ]
    )

    # Save report
    report_path = OUTPUT_DIR / "file_summary.csv"

    summary_df.to_csv(report_path, index=False)

    print("\nFile summary saved at:", report_path)
    print("\nData validation file scan completed.")


if __name__ == "__main__":
    main()
