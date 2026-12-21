
import csv
from pathlib import Path
from collections import defaultdict

# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Input and output files
DUPLICATE_FILE = (
    PROJECT_ROOT / "outputs" / "validation" / "duplicate_records.csv"
)

REGISTER_FILE = (
    PROJECT_ROOT / "outputs" / "validation" / "duplicate_review_register.csv"
)

# Register columns
FIELDNAMES = [
    "source_file",
    "duplicate_group_id",
    "source_row_numbers",
    "transaction_no",
    "reported_group_size",
    "review_decision",
    "reason",
    "review_status",
]


def main():
    if not DUPLICATE_FILE.exists():
        print("ERROR: duplicate_records.csv not found.")
        return

    # Read existing register to preserve manual entries
    existing_records = {}

    if REGISTER_FILE.exists():
        with open(
            REGISTER_FILE, "r", newline="", encoding="utf-8-sig"
        ) as file:
            reader = csv.DictReader(file)

            for row in reader:
                key = (
                    row["source_file"],
                    row["duplicate_group_id"],
                )
                existing_records[key] = row

    # Read duplicate detection report
    groups = defaultdict(list)

    with open(
        DUPLICATE_FILE, "r", newline="", encoding="utf-8-sig"
    ) as file:
        reader = csv.DictReader(file)

        for row in reader:
            key = (
                row["source_file"],
                row["duplicate_group_id"],
            )
            groups[key].append(row)

    final_records = []

    # Create one register entry per duplicate group
    for key, rows in sorted(groups.items()):
        source_file, group_id = key

        row_numbers = sorted(
            {
                int(row["source_row_number"])
                for row in rows
            }
        )

        transaction_numbers = sorted(
            {
                row["TXN_NO"].strip()
                for row in rows
                if row.get("TXN_NO", "").strip()
            }
        )

        reported_sizes = {
            int(row["duplicate_group_size"])
            for row in rows
            if row.get("duplicate_group_size", "").strip()
        }

        reported_size = (
            max(reported_sizes) if reported_sizes else len(row_numbers)
        )

        reason = (
            "Exact duplicate across all columns; "
            "requires source/business confirmation"
        )

        # Flag inconsistencies for manual verification
        if len(row_numbers) != reported_size:
            reason += (
                f"; CHECK REQUIRED: report lists {len(row_numbers)} "
                f"rows but reported group size is {reported_size}"
            )

        # Preserve any existing manual review decision
        existing = existing_records.get(key, {})

        record = {
            "source_file": source_file,
            "duplicate_group_id": group_id,
            "source_row_numbers": ";".join(
                str(number) for number in row_numbers
            ),
            "transaction_no": ";".join(transaction_numbers),
            "reported_group_size": reported_size,
            "review_decision": existing.get(
                "review_decision", "Pending"
            ),
            "reason": existing.get("reason", reason),
            "review_status": existing.get(
                "review_status", "PENDING_MANUAL_REVIEW"
            ),
        }

        final_records.append(record)

    # Save complete register
    with open(
        REGISTER_FILE, "w", newline="", encoding="utf-8-sig"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=FIELDNAMES
        )
        writer.writeheader()
        writer.writerows(final_records)

    print("\nDUPLICATE REVIEW REGISTER GENERATED")
    print("----------------------------------")
    print(f"Duplicate groups: {len(final_records)}")
    print(f"Previous entries preserved: {len(existing_records)}")
    print(f"Register saved: {REGISTER_FILE}")

    print("\nAll groups remain pending manual review.")
    print("No original transaction has been deleted or modified.")


if __name__ == "__main__":
    main()
