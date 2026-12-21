
from pathlib import Path
import pandas as pd


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "validation"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# Valid reconciliation statuses
VALID_STATUSES = [
    "used_as_is",
    "used_after_correction",
    "excluded",
    "pending_review"
]

# Only these statuses count as accounted rows
ACCOUNTED_STATUSES = [
    "used_as_is",
    "used_after_correction",
    "excluded"
]


def read_input_file(file_path):
    """Read CSV or Excel file."""

    suffix = file_path.suffix.lower()

    if suffix == ".csv":
        return pd.read_csv(file_path)

    elif suffix in [".xlsx", ".xls"]:
        return pd.read_excel(file_path)

    else:
        raise ValueError("Unsupported file format")


def create_reconciliation(file_path):
    """Create row-level reconciliation register."""

    df = read_input_file(file_path)

    reconciliation = pd.DataFrame({
        "source_file": file_path.name,

        # Original file row number (header is row 1)
        "source_row_number": range(2, len(df) + 2),

        # Records require manual review initially
        "record_status": "pending_review",

        "correction_details": "",

        "exclusion_reason": "",

        "review_notes": ""
    })

    return reconciliation


def validate_reconciliation(reconciliation):
    """Validate row statuses and reconciliation reasons."""

    reconciliation = reconciliation.copy()

    total_rows = len(reconciliation)

    # Check valid and invalid statuses
    invalid_status = ~reconciliation[
        "record_status"
    ].isin(VALID_STATUSES)

    # Count each status
    used_as_is = int(
        (reconciliation["record_status"] == "used_as_is").sum()
    )

    used_after_correction = int(
        (
            reconciliation["record_status"]
            == "used_after_correction"
        ).sum()
    )

    excluded = int(
        (reconciliation["record_status"] == "excluded").sum()
    )

    pending = int(
        (reconciliation["record_status"] == "pending_review").sum()
    )

    # Corrected records must have correction details
    missing_correction_reason = (
        (
            reconciliation["record_status"]
            == "used_after_correction"
        )
        &
        (
            reconciliation["correction_details"]
            .fillna("")
            .astype(str)
            .str.strip()
            .eq("")
        )
    )

    # Excluded records must have exclusion reasons
    missing_exclusion_reason = (
        (
            reconciliation["record_status"]
            == "excluded"
        )
        &
        (
            reconciliation["exclusion_reason"]
            .fillna("")
            .astype(str)
            .str.strip()
            .eq("")
        )
    )

    # Add validation issue details
    reconciliation["validation_issue"] = ""

    reconciliation.loc[
        invalid_status,
        "validation_issue"
    ] = "Invalid record status"

    reconciliation.loc[
        missing_correction_reason,
        "validation_issue"
    ] = "Correction details required"

    reconciliation.loc[
        missing_exclusion_reason,
        "validation_issue"
    ] = "Exclusion reason required"

    # Count rows that have been properly accounted for
    accounted_mask = (
        reconciliation["record_status"].isin(
            ACCOUNTED_STATUSES
        )
        &
        ~invalid_status
        &
        ~missing_correction_reason
        &
        ~missing_exclusion_reason
    )

    accounted_rows = int(accounted_mask.sum())

    pending_rows = total_rows - accounted_rows

    # Final reconciliation status
    reconciliation_status = (
        "PASS"
        if accounted_rows == total_rows
        else "PENDING_REVIEW"
    )

    summary = {
        "total_input_rows": total_rows,
        "used_as_is": used_as_is,
        "used_after_correction": used_after_correction,
        "excluded": excluded,
        "pending_review": pending_rows,
        "accounted_rows": accounted_rows,
        "invalid_status_rows": int(invalid_status.sum()),
        "missing_correction_details": int(
            missing_correction_reason.sum()
        ),
        "missing_exclusion_reasons": int(
            missing_exclusion_reason.sum()
        ),
        "reconciliation_status": reconciliation_status
    }

    return reconciliation, summary


def main():

    print("HARVESTIQ - ROW RECONCILIATION")
    print("=" * 45)

    input_files = sorted([
        file for file in DATA_DIR.iterdir()
        if file.is_file()
        and file.suffix.lower() in [".csv", ".xlsx", ".xls"]
        and not file.name.startswith("~$")
    ])

    all_reconciliation = []
    summary_results = []

    print("Input files found:", len(input_files))

    if not input_files:

        print("No input files found in data folder.")

    else:

        for file_path in input_files:

            print("\nProcessing:", file_path.name)

            try:

                reconciliation = create_reconciliation(
                    file_path
                )

                reconciliation, summary = validate_reconciliation(
                    reconciliation
                )

                all_reconciliation.append(reconciliation)

                summary["file_name"] = file_path.name

                summary_results.append(summary)

                print("Total rows:", summary["total_input_rows"])
                print("Accounted rows:", summary["accounted_rows"])
                print("Pending review:", summary["pending_review"])

                print(
                    "Invalid status rows:",
                    summary["invalid_status_rows"]
                )

                print(
                    "Status:",
                    summary["reconciliation_status"]
                )

            except Exception as error:

                print("Error:", error)

                summary_results.append({
                    "file_name": file_path.name,
                    "total_input_rows": 0,
                    "used_as_is": 0,
                    "used_after_correction": 0,
                    "excluded": 0,
                    "pending_review": 0,
                    "accounted_rows": 0,
                    "invalid_status_rows": 0,
                    "missing_correction_details": 0,
                    "missing_exclusion_reasons": 0,
                    "reconciliation_status": "READ_ERROR"
                })

    # Combine row-level reports
    if all_reconciliation:

        row_report = pd.concat(
            all_reconciliation,
            ignore_index=True
        )

    else:

        row_report = pd.DataFrame(
            columns=[
                "source_file",
                "source_row_number",
                "record_status",
                "correction_details",
                "exclusion_reason",
                "review_notes",
                "validation_issue"
            ]
        )

    # Save row-level reconciliation report
    row_path = OUTPUT_DIR / "row_reconciliation.csv"

    row_report.to_csv(
        row_path,
        index=False
    )

    # Save reconciliation summary
    summary_df = pd.DataFrame(summary_results)

    summary_path = (
        OUTPUT_DIR / "reconciliation_summary.csv"
    )

    summary_df.to_csv(
        summary_path,
        index=False
    )

    print("\nRow reconciliation report saved at:")
    print(row_path)

    print("\nReconciliation summary saved at:")
    print(summary_path)

    print("\nROW RECONCILIATION COMPLETED")


if __name__ == "__main__":
    main()
