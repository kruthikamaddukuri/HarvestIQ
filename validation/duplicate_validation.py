
from pathlib import Path
import pandas as pd

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "validation"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Personal columns must not appear in validation reports
SENSITIVE_COLUMNS = ["PARTY_NAME", "MOBILE"]


def read_input_file(file_path):
    """Read CSV or Excel input file."""

    suffix = file_path.suffix.lower()

    if suffix == ".csv":
        return pd.read_csv(file_path)

    elif suffix in [".xlsx", ".xls"]:
        return pd.read_excel(file_path, sheet_name=0)

    else:
        raise ValueError("Unsupported file format")


def check_duplicates(file_path):
    """Identify exact duplicate records without deleting them."""

    try:
        df = read_input_file(file_path)

        total_rows = len(df)

        # Identify all occurrences of exact duplicate rows
        duplicate_mask = df.duplicated(keep=False)

        duplicate_rows = df.loc[duplicate_mask].copy()

        # Count extra occurrences after the first occurrence
        duplicate_count = int(
            df.duplicated(keep="first").sum()
        )

        unique_rows = total_rows - duplicate_count

        results = [{
            "file_name": file_path.name,
            "total_rows": total_rows,
            "unique_rows": unique_rows,
            "duplicate_count": duplicate_count,
            "duplicate_records_flagged": int(duplicate_mask.sum()),
            "status": (
                "DUPLICATES_FOUND"
                if duplicate_count > 0
                else "NO_DUPLICATES"
            ),
            "error": ""
        }]

        if not duplicate_rows.empty:

            # Original CSV/Excel row number (header is row 1)
            duplicate_rows.insert(
                0,
                "source_row_number",
                duplicate_rows.index + 2
            )

            # Generate duplicate group IDs
            group_ids = (
                df.groupby(
                    list(df.columns),
                    dropna=False,
                    sort=False
                ).ngroup()
            )

            duplicate_rows.insert(
                0,
                "duplicate_group_id",
                group_ids.loc[duplicate_mask].values + 1
            )

            duplicate_rows.insert(
                0,
                "source_file",
                file_path.name
            )

            # Number of records in each duplicate group
            group_counts = (
                duplicate_rows.groupby("duplicate_group_id")[
                    "duplicate_group_id"
                ].transform("size")
            )

            duplicate_rows["duplicate_group_size"] = group_counts

            duplicate_rows["duplicate_reason"] = (
                "Exact duplicate: all column values match another record"
            )

            duplicate_rows["review_status"] = (
                "PENDING_MANUAL_REVIEW"
            )

            # Redact personal information
            for column in SENSITIVE_COLUMNS:

                if column in duplicate_rows.columns:
                    duplicate_rows[column] = "[REDACTED]"

            return results, duplicate_rows

        return results, pd.DataFrame()

    except Exception as error:

        results = [{
            "file_name": file_path.name,
            "total_rows": 0,
            "unique_rows": 0,
            "duplicate_count": 0,
            "duplicate_records_flagged": 0,
            "status": "READ_ERROR",
            "error": str(error)
        }]

        return results, pd.DataFrame()


def main():

    print("HARVESTIQ - DUPLICATE VALIDATION")
    print("=" * 45)

    input_files = sorted([
        file for file in DATA_DIR.iterdir()
        if file.is_file()
        and file.suffix.lower() in [".csv", ".xlsx", ".xls"]
        and not file.name.startswith("~$")
    ])

    all_results = []
    all_duplicates = []

    print("Input files found:", len(input_files))

    if not input_files:

        print("No input files found in data folder.")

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
                print("Duplicate count:", result["duplicate_count"])
                print(
                    "Duplicate records flagged:",
                    result["duplicate_records_flagged"]
                )
                print("Status:", result["status"])

                if result["error"]:
                    print("Error:", result["error"])

    # Save duplicate summary
    summary_df = pd.DataFrame(all_results)

    summary_path = OUTPUT_DIR / "duplicate_summary.csv"
    summary_df.to_csv(summary_path, index=False)

    # Save duplicate details
    if all_duplicates:

        details_df = pd.concat(
            all_duplicates,
            ignore_index=True
        )

    else:

        details_df = pd.DataFrame(
            columns=[
                "source_file",
                "duplicate_group_id",
                "source_row_number",
                "duplicate_group_size",
                "duplicate_reason",
                "review_status"
            ]
        )

    details_path = OUTPUT_DIR / "duplicate_records.csv"
    details_df.to_csv(details_path, index=False)

    print("\nDuplicate summary saved at:")
    print(summary_path)

    print("\nDuplicate details saved at:")
    print(details_path)

    print("\nDUPLICATE VALIDATION COMPLETED")


if __name__ == "__main__":
    main()
