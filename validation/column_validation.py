
from pathlib import Path
from datetime import datetime
import pandas as pd
import re


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "validation"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# Expected source schema: 18 columns
EXPECTED_COLUMNS = [
    "TXN_DATE", "TYPE", "TXN_NO", "PARTY_CODE",
    "PARTY_NAME", "MOBILE", "VILLAGE", "VARIETY",
    "GRADE", "QTY", "UNIT", "RATE", "AMOUNT",
    "CROP_YEAR", "CURCUMIN", "MARKET", "PAY_DATE",
    "REMARKS"
]


REQUIRED_COLUMNS = [
    "TXN_DATE", "TYPE", "TXN_NO", "VARIETY",
    "GRADE", "QTY", "UNIT", "RATE", "AMOUNT"
]


VALID_UNITS = {
    "bag", "bags", "kg", "kgs",
    "qtl", "quintal", "quintals"
}


VALID_CROP_YEARS = {
    "old", "new", "25-26", "2025-26"
}


DATE_FORMATS = [
    "%Y-%m-%d",
    "%d-%m-%Y",
    "%d/%m/%Y",
    "%d-%m-%y",
    "%d/%m/%y",
    "%d-%b-%y",
    "%d-%b-%Y",
    "%d/%b/%y",
    "%d/%b/%Y"
]


def is_blank(value):
    """Check whether a value is missing or blank."""
    return pd.isna(value) or str(value).strip() == ""


def numeric_values(series):
    """Convert values to numeric for validation."""
    cleaned = series.astype("string").str.strip()
    return pd.to_numeric(cleaned, errors="coerce")


def parse_date_value(value):
    """Parse supported date formats without changing source data."""

    if is_blank(value):
        return True

    value = str(value).strip()

    for date_format in DATE_FORMATS:
        try:
            datetime.strptime(value, date_format)
            return True
        except ValueError:
            continue

    return False


def validate_date(series):
    """Return count of non-blank values that cannot be parsed."""
    invalid_count = 0

    for value in series:
        if not is_blank(value) and not parse_date_value(value):
            invalid_count += 1

    return invalid_count


def validate_mobile(series):
    """
    Check mobile values without printing or exposing phone numbers.

    The source files contain 11-digit values. Their exact
    prefix convention needs confirmation, so these are REVIEW.
    """

    invalid_count = 0
    eleven_digit_count = 0

    for value in series:
        if is_blank(value):
            continue

        digits = re.sub(r"\D", "", str(value))

        if len(digits) == 11:
            eleven_digit_count += 1

        elif len(digits) == 10 and re.fullmatch(r"[6-9]\d{9}", digits):
            continue

        elif len(digits) == 12 and digits.startswith("91"):
            if re.fullmatch(r"[6-9]\d{9}", digits[2:]):
                continue
            invalid_count += 1

        else:
            invalid_count += 1

    return invalid_count, eleven_digit_count


def validate_column_values(df, column):
    """Apply column-specific validation rules."""

    series = df[column]
    invalid_count = 0
    status = "PASS"
    message = "Column validation passed"

    # 1. Required field completeness
    if column in REQUIRED_COLUMNS:
        missing_count = int(series.apply(is_blank).sum())

        if missing_count > 0:
            status = "FAIL"
            invalid_count = missing_count
            message = f"{missing_count} required values are missing"

    # 2. Date validation
    if column in ["TXN_DATE", "PAY_DATE"]:

        invalid_count = validate_date(series)

        if invalid_count > 0:
            status = "FAIL" if column == "TXN_DATE" else "REVIEW"
            message = f"{invalid_count} unrecognised date values"

        elif column == "PAY_DATE":
            message = "Date formats checked; blank payment dates are allowed"

        else:
            message = "Transaction dates checked against supported formats"

    # 3. Numeric fields
    elif column in ["QTY", "RATE", "AMOUNT"]:

        supplied = series[~series.apply(is_blank)]
        converted = numeric_values(supplied)

        invalid_count = int(converted.isna().sum())

        if invalid_count > 0:
            status = "FAIL"
            message = f"{invalid_count} non-numeric values found"

        else:
            negative_count = int((converted < 0).sum())

            if negative_count > 0:
                status = "REVIEW"
                invalid_count = negative_count
                message = f"{negative_count} negative values require review"
            else:
                message = "Numeric values checked"

    # 4. Unit validation
    elif column == "UNIT":

        invalid_count = sum(
            1 for value in series
            if not is_blank(value)
            and str(value).strip().lower() not in VALID_UNITS
        )

        if invalid_count > 0:
            status = "REVIEW"
            message = f"{invalid_count} unrecognised unit values"

        else:
            message = "Unit values checked against accepted unit list"

    # 5. Mobile validation
    elif column == "MOBILE":

        invalid_count, eleven_digit_count = validate_mobile(series)

        if invalid_count > 0:
            status = "REVIEW"
            message = f"{invalid_count} mobile values have unrecognised formats"

        elif eleven_digit_count > 0:
            status = "REVIEW"
            message = (
                f"{eleven_digit_count} values have the observed "
                "11-digit format; prefix convention needs confirmation"
            )

        else:
            message = "Mobile number formats checked"

    # 6. Crop year validation
    elif column == "CROP_YEAR":

        invalid_values = []

        for value in series:
            if is_blank(value):
                continue

            normalized = str(value).strip().lower()

            if normalized not in VALID_CROP_YEARS and normalized != "2026":
                invalid_values.append(value)

        invalid_count = len(invalid_values)

        if invalid_count > 0:
            status = "REVIEW"
            message = f"{invalid_count} unrecognised crop-year values"

        elif any(
            not is_blank(value) and str(value).strip() == "2026"
            for value in series
        ):
            status = "REVIEW"
            message = (
                "Known crop-year labels and formats found; "
                "year-only 2026 values need confirmation"
            )

        else:
            message = "Crop-year labels and formats checked"

    # 7. Curcumin validation
    elif column == "CURCUMIN":

        invalid_count = 0

        for value in series:
            if is_blank(value):
                continue

            normalized = str(value).strip().lower()

            if normalized == "high":
                continue

            numeric_text = normalized.rstrip("%").strip()

            try:
                number = float(numeric_text)

                if number < 0:
                    invalid_count += 1

            except ValueError:
                invalid_count += 1

        if invalid_count > 0:
            status = "REVIEW"
            message = f"{invalid_count} unrecognised curcumin values"

        else:
            message = (
                "Numeric, percentage and descriptive curcumin "
                "values checked"
            )

    # 8. Text field checks
    elif column in [
        "TYPE", "TXN_NO", "PARTY_CODE", "PARTY_NAME",
        "VILLAGE", "VARIETY", "GRADE", "MARKET", "REMARKS"
    ]:

        missing_count = int(series.apply(is_blank).sum())

        if column in REQUIRED_COLUMNS and missing_count > 0:
            status = "FAIL"
            invalid_count = missing_count
            message = f"{missing_count} required text values are missing"

        elif missing_count > 0:
            status = "REVIEW"
            invalid_count = missing_count
            message = f"{missing_count} blank optional text values"

        else:
            message = "Text field completeness checked"

    return {
        "column_name": column,
        "status": status,
        "invalid_count": invalid_count,
        "message": message
    }


def validate_columns(file_path):
    """Validate schema and values for one input file."""

    try:
        if file_path.suffix.lower() == ".csv":
            df = pd.read_csv(file_path)

        elif file_path.suffix.lower() in [".xlsx", ".xls"]:
            df = pd.read_excel(file_path, sheet_name=0)

        else:
            raise ValueError("Unsupported file format")

        # Normalize column names
        df.columns = [
            str(column).strip().upper()
            for column in df.columns
        ]

        actual_columns = list(df.columns)

        missing_columns = [
            column for column in EXPECTED_COLUMNS
            if column not in actual_columns
        ]

        extra_columns = [
            column for column in actual_columns
            if column not in EXPECTED_COLUMNS
        ]

        results = []

        print("Total rows:", len(df))
        print("Total columns:", len(actual_columns))

        # Validate every expected column
        for column in EXPECTED_COLUMNS:

            if column not in actual_columns:
                result = {
                    "file_name": file_path.name,
                    "column_name": column,
                    "status": "FAIL",
                    "invalid_count": 0,
                    "message": "Expected column is missing"
                }

            else:
                result = validate_column_values(df, column)
                result["file_name"] = file_path.name

            results.append(result)

        # Report unexpected columns
        for column in extra_columns:
            results.append({
                "file_name": file_path.name,
                "column_name": column,
                "status": "WARNING",
                "invalid_count": 0,
                "message": "Column not listed in expected schema"
            })

        statuses = [result["status"] for result in results]

        if "FAIL" in statuses or "ERROR" in statuses:
            file_status = "FAIL"
        elif "REVIEW" in statuses:
            file_status = "REVIEW"
        elif "WARNING" in statuses:
            file_status = "WARNING"
        else:
            file_status = "PASS"

        print("File status:", file_status)
        print("Missing columns:", missing_columns)
        print("Extra columns:", extra_columns)

        return results

    except Exception as error:

        print("ERROR:", str(error))

        return [{
            "file_name": file_path.name,
            "column_name": "FILE",
            "status": "ERROR",
            "invalid_count": 0,
            "message": str(error)
        }]


def main():

    print("HARVESTIQ - COLUMN VALIDATION")
    print("=" * 50)

    input_files = [
        file for file in DATA_DIR.iterdir()
        if file.is_file()
        and file.suffix.lower() in [".csv", ".xlsx", ".xls"]
        and not file.name.startswith("~$")
    ]

    all_results = []

    if not input_files:
        print("No input files found in data folder.")

    else:
        for file_path in sorted(input_files):

            print("\nChecking file:", file_path.name)
            print("-" * 50)

            results = validate_columns(file_path)
            all_results.extend(results)

            for result in results:
                print(
                    result["column_name"],
                    "|",
                    result["status"],
                    "|",
                    result["message"]
                )

    report = pd.DataFrame(all_results)

    report_path = OUTPUT_DIR / "column_validation_report.csv"
    report.to_csv(report_path, index=False)

    print("\n" + "=" * 50)
    print("COLUMN VALIDATION COMPLETED")
    print("Report saved at:", report_path)


if __name__ == "__main__":
    main()
