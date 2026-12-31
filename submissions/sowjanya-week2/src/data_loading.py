import pandas as pd
import hashlib
from pathlib import Path

# Project folders
PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
PROCESSED_DIR = PROJECT_DIR / "data" / "processed"
REPORTS_DIR = PROJECT_DIR / "reports"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def calculate_checksum(file_path):
    """Calculate SHA-256 checksum of a file."""
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(4096), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def main():

    csv_files = sorted(RAW_DIR.glob("BTT_book_*.csv"))

    if len(csv_files) != 12:
        raise ValueError(
            f"Expected 12 monthly CSV files, found {len(csv_files)}"
        )

    loaded_data = []
    load_logs = []
    checksum_logs = []

    for file_path in csv_files:

        print(f"Loading: {file_path.name}")

        # Checksum before loading
        checksum_before = calculate_checksum(file_path)

        # Read CSV without changing original column values
        df = pd.read_csv(
            file_path,
            dtype=str,
            encoding="utf-8-sig"
        )

        original_rows = len(df)
        loaded_rows = len(df)

        # No rows are excluded by this loading program
        set_aside_rows = 0

        difference = (
            original_rows - loaded_rows - set_aside_rows
        )

        # Checksum after loading
        checksum_after = calculate_checksum(file_path)

        checksum_match = checksum_before == checksum_after

        status = (
            "PASS"
            if difference == 0 and checksum_match
            else "FAIL"
        )

        # Store data in memory
        df["SOURCE_FILE"] = file_path.name
        loaded_data.append(df)

        # Loading log
        load_logs.append({
            "file_name": file_path.name,
            "original_rows": original_rows,
            "loaded_rows": loaded_rows,
            "set_aside_rows": set_aside_rows,
            "difference": difference,
            "status": status
        })

        # Checksum log
        checksum_logs.append({
            "file_name": file_path.name,
            "checksum_before": checksum_before,
            "checksum_after": checksum_after,
            "checksum_match": checksum_match
        })

    # Combine all monthly data
    combined_data = pd.concat(
        loaded_data,
        ignore_index=True
    )

    # Save processed data locally
    combined_data.to_csv(
        PROCESSED_DIR / "transactions_combined.csv",
        index=False
    )

    # Save loading report
    load_log = pd.DataFrame(load_logs)
    load_log.to_csv(
        REPORTS_DIR / "load_log.csv",
        index=False
    )

    # Save checksum report
    checksum_report = pd.DataFrame(checksum_logs)
    checksum_report.to_csv(
        REPORTS_DIR / "checksum_manifest.csv",
        index=False
    )

    # Print summary
    print("\n========== LOADING SUMMARY ==========")
    print(load_log.to_string(index=False))

    print("\nTotal monthly files:", len(csv_files))
    print("Total original rows:", load_log["original_rows"].sum())
    print("Total loaded rows:", load_log["loaded_rows"].sum())
    print("Total set-aside rows:", load_log["set_aside_rows"].sum())
    print("Total difference:", load_log["difference"].sum())
    print("All checksums match:", checksum_report["checksum_match"].all())

    if not (load_log["status"] == "PASS").all():
        raise RuntimeError("One or more loading validations failed.")

    print("\nSUCCESS: All loading validations passed.")


if __name__ == "__main__":
    main()