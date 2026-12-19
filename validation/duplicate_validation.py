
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


def check_duplicates(file_path):
    """Identify duplicate records without deleting them."""

    try:
        df = read_input_file(file_path)

        total_rows = len(df)

        # Identify all occurrences of duplicate rows
        duplicate_mask = df.duplicated(keep=False)

        duplicate_rows = df[duplicate_mask].copy()

        duplicate_count = int(df.duplicated(keep="first").sum())

        unique_rows = total_rows - duplicate_count

        results = []

        results.append({
            "file_name": file_path.name,
            "total_rows": total_rows,
            "unique_rows": unique_rows,
            "duplicate_count": duplicate_count,
            "status": (
                "DUPLICATES_FOUND"
                if duplicate_count > 0
                else "NO_DUPLICATES"
            ),
            "error": ""
        })

        # Save duplicate row details separately
        if not duplicate_rows.empty:

            duplicate_rows.insert(
                0,
                "source_file",
                file_path.name
            )

            return results, duplicate_rows

        return results, pd.DataFrame()

    except Exception as error:

        results = [{
            "file_name": file_path.name,
            "total_rows": 0,
            "unique_rows": 0,
            "duplicate_count": 0,
            "status": "READ_ERROR",
            "error": str(error)
        }]

        return results, pd.DataFrame()


def main():

    print("HARVESTIQ - DUPLICATE VALIDATION")
    print("=" * 40)

    input_files = [
        file for file in DATA_DIR.iterdir()
        if file.is_file()
        and file.suffix.lower() in [".csv", ".xlsx", ".xls"]
        and not file.name.startswith("~$")
    ]

    all_results = []
    all_duplicates = []

    print("Input files found:", len(input_files))

    if not input_files:

        print("No input files found in data folder.")
        print("Duplicate validation will run when approved files are available.")

    else:

        for file_path in input_files:

            print("\nChecking file:", file_path.name)

            results, duplicate_rows = check_duplicates(file_path)

            all_results.extend(results)

            if not duplicate_rows.empty:
                all_duplicates.append(duplicate_rows)

            for result in results:

                print("Total rows:", result["total_rows"])
                print("Unique rows:", result["unique_rows"])
                print("Duplicate rows:", result["duplicate_count"])
                print("Status:", result["status"])

                if result["error"]:
                    print("Error:", result["error"])

    # Create summary report
    summary_df = pd.DataFrame(
        all_results,
        columns=[
            "file_name",
            "total_rows",
            "unique_rows",
            "duplicate_count",
            "status",
            "error"
        ]
    )

    summary_path = OUTPUT_DIR / "duplicate_summary.csv"

    summary_df.to_csv(summary_path, index=False)

    # Create duplicate details report
    if all_duplicates:
        details_df = pd.concat(all_duplicates, ignore_index=True)
    else:
        details_df = pd.DataFrame()

    details_path = OUTPUT_DIR / "duplicate_records.csv"

    details_df.to_csv(details_path, index=False)

    print("\nDuplicate summary saved at:")
    print(summary_path)

    print("\nDuplicate records saved at:")
    print(details_path)

    print("\nDuplicate validation completed.")


if __name__ == "__main__":
    main()
