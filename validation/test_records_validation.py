
from pathlib import Path
import pandas as pd
import re


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "validation"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# Possible test-related keywords
TEST_KEYWORDS = [
    "test",
    "testing",
    "sample",
    "demo",
    "dummy",
    "training",
    "trial",
    "placeholder",
    "mock",
    "fake"
]

# Personal information must not appear in reports
SENSITIVE_COLUMNS = [
    "PARTY_NAME",
    "MOBILE"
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


def identify_test_candidates(file_path):
    """Identify possible test records for manual review."""

    df = read_input_file(file_path)

    candidate_mask = pd.Series(
        False,
        index=df.index
    )

    matched_keywords = {}
    matched_columns = {}

    # Do not scan personal information columns
    text_columns = [
        column
        for column in df.select_dtypes(
            include=["object", "string"]
        ).columns
        if str(column).strip().upper() not in SENSITIVE_COLUMNS
    ]

    # Search for test-related keywords
    for column in text_columns:

        for keyword in TEST_KEYWORDS:

            column_mask = (
                df[column]
                .astype("string")
                .str.contains(
                    rf"\b{re.escape(keyword)}\b",
                    case=False,
                    na=False,
                    regex=True
                )
            )

            for row_index in df.index[column_mask]:

                candidate_mask.loc[row_index] = True

                matched_keywords.setdefault(
                    row_index, set()
                ).add(keyword)

                matched_columns.setdefault(
                    row_index, set()
                ).add(str(column))

    # Extract candidate rows
    candidates = df[candidate_mask].copy()

    if not candidates.empty:

        # Add audit information
        candidates.insert(
            0,
            "source_file",
            file_path.name
        )

        candidates.insert(
            1,
            "source_row_number",
            [index + 2 for index in candidates.index]
        )

        candidates["matched_keywords"] = [
            ", ".join(sorted(matched_keywords[index]))
            for index in candidates.index
        ]

        candidates["matched_columns"] = [
            ", ".join(sorted(matched_columns[index]))
            for index in candidates.index
        ]

        candidates["exclusion_reason"] = (
            "Test-related keyword detected; "
            "manual confirmation required"
        )

        candidates["review_status"] = (
            "PENDING_MANUAL_CONFIRMATION"
        )

        # Redact sensitive fields
        for column in SENSITIVE_COLUMNS:

            if column in candidates.columns:
                candidates[column] = "[REDACTED]"

    summary = {
        "file_name": file_path.name,
        "total_rows": len(df),
        "candidate_rows": int(candidate_mask.sum()),
        "confirmed_test_rows": 0,
        "status": (
            "REVIEW_REQUIRED"
            if candidate_mask.any()
            else "NO_CANDIDATES_FOUND"
        )
    }

    return summary, candidates


def main():

    print("HARVESTIQ - TEST RECORD VALIDATION")
    print("=" * 45)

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
        print(
            "Validation will run when approved files are available."
        )

    else:

        for file_path in input_files:

            print("\nChecking file:", file_path.name)

            try:

                summary, candidates = identify_test_candidates(
                    file_path
                )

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
    summary_df = pd.DataFrame(
        all_summaries,
        columns=[
            "file_name",
            "total_rows",
            "candidate_rows",
            "confirmed_test_rows",
            "status"
        ]
    )

    summary_path = (
        OUTPUT_DIR / "test_records_summary.csv"
    )

    summary_df.to_csv(
        summary_path,
        index=False
    )

    # Save candidate details
    if all_candidates:

        candidate_df = pd.concat(
            all_candidates,
            ignore_index=True
        )

    else:

        candidate_df = pd.DataFrame(
            columns=[
                "source_file",
                "source_row_number",
                "matched_keywords",
                "matched_columns",
                "exclusion_reason",
                "review_status"
            ]
        )

    candidate_path = (
        OUTPUT_DIR / "test_record_candidates.csv"
    )

    candidate_df.to_csv(
        candidate_path,
        index=False
    )

    print("\nTest record summary saved at:")
    print(summary_path)

    print("\nTest record candidates saved at:")
    print(candidate_path)

    print("\nTEST RECORD VALIDATION COMPLETED")


if __name__ == "__main__":
    main()
