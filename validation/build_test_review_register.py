
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

SUMMARY_FILE = (
    PROJECT_ROOT / "outputs" / "validation" / "test_records_summary.csv"
)

OUTPUT_FILE = (
    PROJECT_ROOT / "outputs" / "validation" / "test_record_review_register.csv"
)


def main():
    if not SUMMARY_FILE.exists():
        print("ERROR: test_records_summary.csv not found.")
        return

    df = pd.read_csv(SUMMARY_FILE)

    df["review_decision"] = "Pending"
    df["review_reason"] = (
        "No keyword-based test candidates found; "
        "manual/business confirmation pending"
    )
    df["review_status"] = "PENDING_MANUAL_REVIEW"

    df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")

    print("\nTEST RECORD REVIEW REGISTER GENERATED")
    print("------------------------------------")
    print(f"Files reviewed: {len(df)}")
    print(f"Candidate rows: {df['candidate_rows'].sum()}")
    print(f"Register saved: {OUTPUT_FILE}")
    print("All files remain pending manual/business confirmation.")


if __name__ == "__main__":
    main()
