
from pathlib import Path
import pandas as pd


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "validation"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


VALID_STATUSES = [
    "used_as_is",
    "used_after_correction",
    "excluded"
]


def create_reconciliation(file_path):
    """Create an initial row reconciliation register."""

    if file_path.suffix.lower() == ".csv":
        df = pd.read_csv(file_path)
    else:
        df = pd.read_excel(file_path)

    reconciliation = pd.DataFrame({
        "source_file": file_path.name,
        "source_row_number": range(1, len(df) + 1),
        "record_status": "pending_review",
        "correction_details": "",
        "exclusion_reason": ""
    })

    return reconciliation


def validate_reconciliation(reconciliation):
    """Check row counts and reconciliation statuses."""

    total_rows = len(reconciliation)

    used_as_is = (
        reconciliation["record_status"] == "used_as_is"
    ).sum()

    used_after_correction = (
        reconciliation["record_status"] == "used_after_correction"
    ).sum()

    excluded = (
        reconciliation["record_status"] == "excluded"
    ).sum()

    pending = (
        reconciliation["record_status"] == "pending_review"
    ).sum()

    accounted_rows = (
        used_as_is + used_after_correction + excluded
    )

    return {
        "total_input_rows": total_rows,
        "used_as_is": int(used_as_is),
        "used_after_correction": int(used_after_correction),
        "excluded": int(excluded),
        "pending_review": int(pending),
        "accounted_rows": int(accounted_rows),
        "reconciliation_status": (
            "PASS"
            if accounted_rows == total_rows and pending == 0
            else "PENDING_REVIEW"
        )
    }


def main():

    print("HARVESTIQ - ROW RECONCILIATION")
    print("=" * 40)

    input_files = [
        file for file in DATA_DIR.iterdir()
        if file.is_file()
        and file.suffix.lower() in [".csv", ".xlsx", ".xls"]
        and not file.name.startswith("~$")
    ]

    all_reconciliation = []
    summary_results = []

    print("Input files found:", len(input_files))

    if not input_files:
        print("No input files found in data folder.")

    else:

        for file_path in input_files:

            print("\nProcessing:", file_path.name)

            try:
                reconciliation = create_reconciliation(file_path)

                summary = validate_reconciliation(
                    reconciliation
                )

                all_reconciliation.append(reconciliation)

                summary["file_name"] = file_path.name

                summary_results.append(summary)

                print("Total rows:", summary["total_input_rows"])
                print("Pending review:", summary["pending_review"])
                print("Status:", summary["reconciliation_status"])

            except Exception as error:

                print("Error:", error)

    # Save row-level reconciliation register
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
                "exclusion_reason"
            ]
        )

    row_path = OUTPUT_DIR / "row_reconciliation.csv"

    row_report.to_csv(row_path, index=False)

    # Save summary report
    summary_df = pd.DataFrame(summary_results)

    summary_path = OUTPUT_DIR / "reconciliation_summary.csv"

    summary_df.to_csv(summary_path, index=False)

    print("\nRow reconciliation report saved at:")
    print(row_path)

    print("\nReconciliation summary saved at:")
    print(summary_path)

    print("\nRow reconciliation setup completed.")


if __name__ == "__main__":
    main()
