
from pathlib import Path
import pandas as pd


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "validation"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# Words that may indicate test or sample records.
# These are only candidates, not automatic exclusions.
TEST_KEYWORDS = [
    "test",
    "sample",
    "demo",
    "dummy",
    "training"
]


def read_input_file(file_path):
    """Read CSV or Excel file."""

    if file_path.suffix.lower() == ".csv":
        return pd.read_csv(file_path)

    return pd.read_excel(file_path)


def identify_test_candidates(file_path):
    """Identify possible test records for manual review."""

    df = read_input_file(file_path)

    candidate_mask = pd.Series(False, index=df.index)

    # Search text columns for test-related keywords
    text_columns = df.select_dtypes(
        include=["object", "string"]
    ).columns

    for column in text_columns:

        column_mask = (
            df[column]
            .astype("string")
            .str.contains(
                "|".join(TEST_KEYWORDS),
                case=False,
                na=False,
                regex=True
            )
        )

        candidate_mask = candidate_mask | column_mask

    candidates = df[candidate_mask].copy()

    if not candidates.empty:

        candidates.insert(
            0,
            "source_file",
            file_path.name
        )

        candidates.insert(
            1,
            "review_status",
            "PENDING_MANUAL_CONFIRMATION"
        )

        candidates.insert(
            2,
            "exclusion_reason",
            "Possible test-related keyword found; review required"
        )

    summary = {
        "file_name": file_path.name,
        "total_rows": len(df),
        "candidate_rows": int(candidate_mask.sum()),
        "confirmed_test_rows": 0,
        "status": "REVIEW_REQUIRED"
        if candidate_mask.any()
        else "NO_CANDIDATES_FOUND"
    }

    return summary, candidates


def main():

    print("HARVESTIQ - TEST RECORD VALIDATION")
    print("=" * 42)

    input_files = [
        file for file in DATA_DIR.iterdir()
        if file.is_file()
        and file.suffix.lower() in [".csv", ".xlsx", ".xls"]
        and not file.name.startswith("~$")
    ]

    all_summaries = []
    all_candidates = []

    print("Input files found:", len(input_files))

    if not input_files:

        print("No input files found in data folder.")
        print("Test record validation will run when approved files are available.")

    else:

        for file_path in input_files:

            print("\nChecking file:", file_path.name)

            try:

                summary, candidates = identify_test_candidates(file_path)

                all_summaries.append(summary)

                if not candidates.empty:
                    all_candidates.append(candidates)

                print("Total rows:", summary["total_rows"])
                print("Candidate rows:", summary["candidate_rows"])
                print("Status:", summary["status"])

            except Exception as error:

                print("Could not process file:", error)

                all_summaries.append({
                    "file_name": file_path.name,
                    "total_rows": 0,
                    "candidate_rows": 0,
                    "confirmed_test_rows": 0,
                    "status": "READ_ERROR"
                })

    # Save summary report
    summary_df = pd.DataFrame(all_summaries)

    summary_path = OUTPUT_DIR / "test_records_summary.csv"

    summary_df.to_csv(summary_path, index=False)

    # Save candidate records for manual review
    if all_candidates:
        candidate_df = pd.concat(
            all_candidates,
            ignore_index=True
        )
    else:
        candidate_df = pd.DataFrame()

    candidate_path = OUTPUT_DIR / "test_record_candidates.csv"

    candidate_df.to_csv(candidate_path, index=False)

    print("\nTest record summary saved at:")
    print(summary_path)

    print("\nTest record candidates saved at:")
    print(candidate_path)

    print("\nTest record validation completed.")


if __name__ == "__main__":
    main()
