
from pathlib import Path
import pandas as pd

# Import validation modules
import column_validation
import missing_values
import duplicate_validation
import test_records_validation
import row_reconciliation


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "validation"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# Columns for an empty test-record candidates report
TEST_CANDIDATE_COLUMNS = [
    "source_file",
    "source_row_number",
    "TXN_DATE",
    "TYPE",
    "TXN_NO",
    "PARTY_CODE",
    "PARTY_NAME",
    "MOBILE",
    "VILLAGE",
    "VARIETY",
    "GRADE",
    "QTY",
    "UNIT",
    "RATE",
    "AMOUNT",
    "CROP_YEAR",
    "CURCUMIN",
    "MARKET",
    "PAY_DATE",
    "REMARKS",
    "matched_keywords",
    "matched_columns",
    "exclusion_reason",
    "review_status"
]


def find_input_files():
    """Find all supported input files."""

    supported_extensions = [".csv", ".xlsx", ".xls"]

    if not DATA_DIR.exists():
        DATA_DIR.mkdir(parents=True, exist_ok=True)

    return sorted([
        file_path
        for file_path in DATA_DIR.iterdir()
        if file_path.is_file()
        and file_path.suffix.lower() in supported_extensions
        and not file_path.name.startswith("~$")
    ])


def get_file_info(file_path):
    """Get basic information about an input file."""

    try:
        if file_path.suffix.lower() == ".csv":
            df = pd.read_csv(file_path)
        else:
            df = pd.read_excel(file_path, sheet_name=0)

        return {
            "file_name": file_path.name,
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "status": "READ_SUCCESSFULLY",
            "error": ""
        }

    except Exception as error:
        return {
            "file_name": file_path.name,
            "total_rows": 0,
            "total_columns": 0,
            "status": "READ_FAILED",
            "error": str(error)
        }


def save_report(data, report_name, columns=None):
    """Save validation results to CSV."""

    report = pd.DataFrame(data, columns=columns)
    report_path = OUTPUT_DIR / report_name

    report.to_csv(report_path, index=False)

    print("Report saved:", report_path.name)


def save_all_reports(
    file_summaries,
    column_results,
    missing_results,
    duplicate_summaries,
    duplicate_details,
    test_summaries,
    test_candidates,
    reconciliation_rows,
    reconciliation_summaries
):
    """Save all generated validation reports."""

    print("\n" + "=" * 50)
    print("SAVING VALIDATION REPORTS")
    print("=" * 50)

    # 1. File summary
    save_report(file_summaries, "file_summary.csv")

    # 2. Column validation report
    save_report(column_results, "column_validation_report.csv")

    # 3. Missing values report
    save_report(missing_results, "missing_values_report.csv")

    # 4. Duplicate summary
    save_report(duplicate_summaries, "duplicate_summary.csv")

    # 5. Duplicate records
    if duplicate_details:
        duplicate_df = pd.concat(
            duplicate_details,
            ignore_index=True
        )
    else:
        duplicate_df = pd.DataFrame()

    duplicate_df.to_csv(
        OUTPUT_DIR / "duplicate_records.csv",
        index=False
    )

    print("Report saved: duplicate_records.csv")

    # 6. Test records summary
    save_report(test_summaries, "test_records_summary.csv")

    # 7. Test record candidates
    if test_candidates:
        candidate_df = pd.concat(
            test_candidates,
            ignore_index=True
        )
    else:
        candidate_df = pd.DataFrame(
            columns=TEST_CANDIDATE_COLUMNS
        )

    candidate_df.to_csv(
        OUTPUT_DIR / "test_record_candidates.csv",
        index=False
    )

    print("Report saved: test_record_candidates.csv")

    # 8. Row reconciliation
    if reconciliation_rows:
        row_df = pd.concat(
            reconciliation_rows,
            ignore_index=True
        )
    else:
        row_df = pd.DataFrame()

    row_df.to_csv(
        OUTPUT_DIR / "row_reconciliation.csv",
        index=False
    )

    print("Report saved: row_reconciliation.csv")

    # 9. Reconciliation summary
    save_report(
        reconciliation_summaries,
        "reconciliation_summary.csv"
    )


def run_pipeline():

    print("\nHARVESTIQ - CENTRAL VALIDATION PIPELINE")
    print("=" * 50)

    input_files = find_input_files()

    print("Input files found:", len(input_files))

    if not input_files:
        print("\nNo approved input files found in data folder.")
        print("Pipeline cannot continue without input files.")
        return

    # Collect validation results
    file_summaries = []
    column_results = []
    missing_results = []
    duplicate_summaries = []
    duplicate_details = []
    test_summaries = []
    test_candidates = []
    reconciliation_rows = []
    reconciliation_summaries = []

    pipeline_failed = False
    failure_reasons = []

    for file_path in input_files:

        print("\n" + "=" * 50)
        print("PROCESSING FILE:", file_path.name)
        print("=" * 50)

        # 1. Basic file information
        file_info = get_file_info(file_path)
        file_summaries.append(file_info)

        if file_info["status"] == "READ_FAILED":

            message = (
                f"{file_path.name}: "
                f"{file_info['error']}"
            )

            print("ERROR:", message)

            failure_reasons.append(message)
            pipeline_failed = True
            break

        print("Total rows:", file_info["total_rows"])
        print("Total columns:", file_info["total_columns"])

        # 2. Column validation
        print("\nRunning column validation...")

        results = column_validation.validate_columns(file_path)
        column_results.extend(results)

        column_failed = False

        for result in results:

            print(
                result["column_name"],
                "|",
                result["status"],
                "|",
                result["message"]
            )

            if str(result["status"]).upper() in ["FAIL", "ERROR"]:
                column_failed = True

        if column_failed:

            message = (
                f"{file_path.name}: "
                "Required column validation failed."
            )

            print("\nERROR:", message)

            failure_reasons.append(message)
            pipeline_failed = True
            break

        # 3. Missing value validation
        print("\nRunning missing value validation...")

        results = missing_values.check_missing_values(file_path)
        missing_results.extend(results)

        missing_failed = False

        for result in results:

            print(
                result["column_name"],
                "| Missing:",
                result["missing_count"],
                "| Status:",
                result["status"]
            )

            if str(result["status"]).upper() == "FAIL":
                missing_failed = True

        if missing_failed:

            message = (
                f"{file_path.name}: "
                "Required field missing-value validation failed."
            )

            print("\nERROR:", message)

            failure_reasons.append(message)
            pipeline_failed = True
            break

        # 4. Duplicate validation
        print("\nRunning duplicate validation...")

        summaries, details = duplicate_validation.check_duplicates(
            file_path
        )

        duplicate_summaries.extend(summaries)

        if not details.empty:
            duplicate_details.append(details)

        for result in summaries:
            print(
                "Duplicate count:",
                result["duplicate_count"],
                "| Status:",
                result["status"]
            )

        # 5. Test record validation
        print("\nRunning test record validation...")

        summary, candidates = (
            test_records_validation.identify_test_candidates(
                file_path
            )
        )

        test_summaries.append(summary)

        if not candidates.empty:
            test_candidates.append(candidates)

        print("Test candidates:", summary["candidate_rows"])
        print("Status:", summary["status"])

        # 6. Row reconciliation
        print("\nRunning row reconciliation...")

        reconciliation = row_reconciliation.create_reconciliation(
            file_path
        )

        reconciliation, summary = (
            row_reconciliation.validate_reconciliation(
                reconciliation
            )
        )

        reconciliation_rows.append(reconciliation)

        summary["file_name"] = file_path.name
        reconciliation_summaries.append(summary)

        print("Accounted rows:", summary["accounted_rows"])
        print("Pending review:", summary["pending_review"])
        print("Status:", summary["reconciliation_status"])

    # Save reports even if a required validation fails
    save_all_reports(
        file_summaries,
        column_results,
        missing_results,
        duplicate_summaries,
        duplicate_details,
        test_summaries,
        test_candidates,
        reconciliation_rows,
        reconciliation_summaries
    )

    # Final pipeline status
    print("\n" + "=" * 50)

    if pipeline_failed:

        print("CENTRAL VALIDATION PIPELINE FAILED")
        print("Reason(s):")

        for reason in failure_reasons:
            print("-", reason)

        print("Further processing was stopped.")
        print("Reports for completed checks have been saved.")

    else:

        print("CENTRAL VALIDATION PIPELINE COMPLETED")
        print("All input files passed required checks.")

    print("Files attempted:", len(file_summaries))
    print("Reports saved in outputs/validation/")
    print("=" * 50)


def main():
    run_pipeline()


if __name__ == "__main__":
    main()
