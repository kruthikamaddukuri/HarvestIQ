
from pathlib import Path
import pandas as pd
import re

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "raw" / "monthly"
CLEAN_DIR = BASE_DIR / "data" / "clean"
RESTRICTED_DIR = BASE_DIR / "data" / "restricted"

OUTPUT_FILE = CLEAN_DIR / "transactions_standardized.csv"
SUMMARY_FILE = CLEAN_DIR / "standardization_summary.csv"

REVIEW_FILE = (
    RESTRICTED_DIR / "missing_party_match_review_INTERNAL.csv"
)

CLEAN_DIR.mkdir(parents=True, exist_ok=True)
RESTRICTED_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. REQUIRED COLUMNS
# --------------------------------------------------

REQUIRED_COLUMNS = [
    "TXN_NO",
    "TXN_DATE",
    "TYPE",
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
    "MARKET",
    "PAY_DATE",
    "REMARKS",
    "CROP_YEAR",
    "CURCUMIN"
]


# --------------------------------------------------
# 3. QUANTITY CONVERSION
# --------------------------------------------------

UNIT_FACTORS = {
    "bag": 0.70,
    "bags": 0.70,
    "kg": 0.01,
    "kgs": 0.01,
    "qtl": 1.0,
    "quintal": 1.0,
    "quintals": 1.0
}


# --------------------------------------------------
# 4. HELPER FUNCTIONS
# --------------------------------------------------

def normalize(value):
    if pd.isna(value):
        return ""

    return re.sub(
        r"\s+",
        " ",
        str(value).strip()
    ).casefold()


def party_role(transaction_type):

    value = normalize(transaction_type)

    if value in ["purchase", "kharid", "pur"]:
        return "F"

    if value in ["sale", "desp"]:
        return "B"

    raise ValueError(
        f"Unknown transaction type: {transaction_type}"
    )


def clean_code(value):

    if pd.isna(value):
        return ""

    return str(value).strip()


# --------------------------------------------------
# 5. LOAD ALL 12 MONTHLY FILES
# --------------------------------------------------

files = sorted(RAW_DIR.glob("*.csv"))

if len(files) != 12:
    raise ValueError(
        f"Expected 12 monthly CSV files, but found {len(files)}."
    )

monthly_data = []

for file in files:

    print(f"Reading: {file.name}")

    df = pd.read_csv(
        file,
        dtype={
            "PARTY_CODE": "string",
            "MOBILE": "string"
        }
    )

    df.columns = (
        df.columns
        .str.strip()
        .str.upper()
    )

    missing_columns = (
        set(REQUIRED_COLUMNS) - set(df.columns)
    )

    if missing_columns:
        raise ValueError(
            f"{file.name} is missing columns: "
            f"{sorted(missing_columns)}"
        )

    df = df[REQUIRED_COLUMNS].copy()

    # Keep source information for auditing
    df["SOURCE_FILE"] = file.name
    df["SOURCE_ROW"] = range(2, len(df) + 2)

    monthly_data.append(df)


data = pd.concat(
    monthly_data,
    ignore_index=True
)

original_rows = len(data)

print("\nMonthly files loaded:", len(files))
print("Total transaction rows:", original_rows)


# --------------------------------------------------
# 6. IDENTIFY FARMERS AND BUYERS
# --------------------------------------------------

data["_ROLE"] = data["TYPE"].apply(party_role)

data["_ORIGINAL_PARTY_CODE"] = (
    data["PARTY_CODE"].apply(clean_code)
)

missing_codes = (
    data["_ORIGINAL_PARTY_CODE"] == ""
)

known_codes = data.loc[
    ~missing_codes,
    ["_ROLE", "_ORIGINAL_PARTY_CODE"]
].copy()

known_codes_by_role = {
    role: set(
        known_codes.loc[
            known_codes["_ROLE"] == role,
            "_ORIGINAL_PARTY_CODE"
        ]
    )
    for role in ["F", "B"]
}


# --------------------------------------------------
# 7. READ MANUALLY APPROVED MATCHES
# --------------------------------------------------

data["_APPROVED_CODE"] = ""

if REVIEW_FILE.exists():

    review = pd.read_csv(
        REVIEW_FILE,
        dtype="string"
    )

    required_review_columns = [
        "TXN_NO",
        "SOURCE_FILE",
        "SOURCE_ROW",
        "ROLE",
        "MATCH_STATUS",
        "POSSIBLE_ORIGINAL_CODES"
    ]

    missing_review_columns = (
        set(required_review_columns) - set(review.columns)
    )

    if missing_review_columns:
        raise ValueError(
            "Review file is missing columns: "
            f"{sorted(missing_review_columns)}"
        )

    # Create approval column if it does not exist.
    # Leave it blank until a match is manually verified.
    if "APPROVED_PARTY_CODE" not in review.columns:

        review["APPROVED_PARTY_CODE"] = ""

        review.to_csv(
            REVIEW_FILE,
            index=False
        )

        print(
            "\nAPPROVED_PARTY_CODE column created "
            "in the internal review file."
        )

    review["APPROVED_PARTY_CODE"] = (
        review["APPROVED_PARTY_CODE"]
        .fillna("")
        .str.strip()
    )

    review["SOURCE_ROW"] = (
        pd.to_numeric(
            review["SOURCE_ROW"],
            errors="raise"
        )
        .astype(int)
    )

    # Only rows with an explicitly entered approval
    approved = review[
        review["APPROVED_PARTY_CODE"] != ""
    ].copy()

    if not approved.empty:

        # Only strong candidate matches can be approved.
        valid_status = (
            approved["MATCH_STATUS"]
            == "EXACT_NAME_MOBILE_ROLE_UNIQUE_CODE"
        )

        if not valid_status.all():
            raise ValueError(
                "Only EXACT_NAME_MOBILE_ROLE_UNIQUE_CODE "
                "records can be approved automatically."
            )

        # Check that the approved code is exactly the
        # single suggested original code.
        for _, row in approved.iterrows():

            suggested_code = clean_code(
                row["POSSIBLE_ORIGINAL_CODES"]
            )

            approved_code = clean_code(
                row["APPROVED_PARTY_CODE"]
            )

            if not suggested_code:
                raise ValueError(
                    "An approved row has no suggested code."
                )

            if suggested_code != approved_code:
                raise ValueError(
                    "Approved code does not match the "
                    "single suggested code. Check the "
                    "internal review file."
                )

            role = clean_code(row["ROLE"])

            if role not in ["F", "B"]:
                raise ValueError(
                    "Invalid role in approval file."
                )

            if approved_code not in known_codes_by_role[role]:
                raise ValueError(
                    "Approved code does not exist among "
                    "known original codes for that role."
                )

        # Check for duplicate approval keys
        approval_keys = [
            "TXN_NO",
            "SOURCE_FILE",
            "SOURCE_ROW"
        ]

        if approved.duplicated(
            subset=approval_keys
        ).any():

            raise ValueError(
                "Duplicate transaction records found "
                "in the approval file."
            )

        # Prepare approval data
        approved = approved[
            approval_keys + ["APPROVED_PARTY_CODE"]
        ].copy()

        approved["SOURCE_ROW"] = (
            pd.to_numeric(
                approved["SOURCE_ROW"],
                errors="raise"
            ).astype(int)
        )

        data["SOURCE_ROW"] = (
            data["SOURCE_ROW"].astype(int)
        )

        # Match approvals to the exact source transaction
        data = data.merge(
            approved,
            on=approval_keys,
            how="left",
            validate="one_to_one"
        )

        data["_APPROVED_CODE"] = (
            data["APPROVED_PARTY_CODE"]
            .fillna("")
            .apply(clean_code)
        )

        data = data.drop(
            columns=["APPROVED_PARTY_CODE"]
        )

        # Confirm that an approval was not applied
        # to a transaction that already has a code.
        invalid_approval = (
            (data["_APPROVED_CODE"] != "")
            & (~missing_codes)
        )

        if invalid_approval.any():
            raise ValueError(
                "An approval matched a transaction "
                "that already has an original party code."
            )

else:

    print(
        "\nNo internal review file found. "
        "Missing party codes will remain unresolved."
    )


# --------------------------------------------------
# 8. ASSIGN PARTY MATCH STATUS
# --------------------------------------------------

data["PARTY_MATCH_STATUS"] = "EXISTING_CODE"

missing_codes = (
    data["_ORIGINAL_PARTY_CODE"] == ""
)

data.loc[
    missing_codes,
    "PARTY_MATCH_STATUS"
] = "UNRESOLVED"

approved_mask = (
    missing_codes
    & (data["_APPROVED_CODE"] != "")
)

data.loc[
    approved_mask,
    "PARTY_MATCH_STATUS"
] = "APPROVED_MATCH"


# --------------------------------------------------
# 9. USE APPROVED CODES ONLY
# --------------------------------------------------

data["_FINAL_ORIGINAL_CODE"] = (
    data["_ORIGINAL_PARTY_CODE"].copy()
)

data.loc[
    approved_mask,
    "_FINAL_ORIGINAL_CODE"
] = data.loc[
    approved_mask,
    "_APPROVED_CODE"
]


# --------------------------------------------------
# 10. CREATE ANONYMOUS PARTY CODES
# --------------------------------------------------

data["PARTY_CODE"] = ""

identified = (
    data["_FINAL_ORIGINAL_CODE"] != ""
)

data["_IDENTITY_KEY"] = ""

data.loc[
    identified,
    "_IDENTITY_KEY"
] = (
    data.loc[identified, "_ROLE"]
    + "|"
    + data.loc[identified, "_FINAL_ORIGINAL_CODE"]
)

mapping = {}

for role in ["F", "B"]:

    role_keys = sorted(
        data.loc[
            data["_ROLE"] == role,
            "_IDENTITY_KEY"
        ].loc[lambda x: x != ""].unique()
    )

    for number, key in enumerate(
        role_keys,
        start=1
    ):

        mapping[key] = f"{role}{number:03d}"


data.loc[
    identified,
    "PARTY_CODE"
] = data.loc[
    identified,
    "_IDENTITY_KEY"
].map(mapping)


# --------------------------------------------------
# 11. STANDARDIZE QUANTITIES TO QUINTALS
# --------------------------------------------------

data["QTY"] = pd.to_numeric(
    data["QTY"],
    errors="raise"
)

units = (
    data["UNIT"]
    .astype("string")
    .str.strip()
    .str.casefold()
)

unknown_units = sorted(
    set(units.dropna()) - set(UNIT_FACTORS)
)

if unknown_units:

    raise ValueError(
        f"Unknown quantity units: {unknown_units}"
    )

if units.isna().any():

    raise ValueError(
        "Some quantity units are missing."
    )

data["QTY"] = (
    data["QTY"]
    * units.map(UNIT_FACTORS)
).round(4)

data["UNIT"] = "Qtl"


# --------------------------------------------------
# 12. REMOVE PERSONAL AND INTERNAL FIELDS
# --------------------------------------------------

columns_to_remove = [
    "PARTY_NAME",
    "MOBILE",
    "VILLAGE",
    "REMARKS",
    "_ROLE",
    "_ORIGINAL_PARTY_CODE",
    "_APPROVED_CODE",
    "_FINAL_ORIGINAL_CODE",
    "_IDENTITY_KEY"
]

data = data.drop(
    columns=columns_to_remove,
    errors="ignore"
)


# --------------------------------------------------
# 13. CHECK ROW COUNTS
# --------------------------------------------------

if len(data) != original_rows:

    raise ValueError(
        "Row count changed during processing."
    )

if data["SOURCE_FILE"].isna().any():

    raise ValueError(
        "Some source file references are missing."
    )

if data["SOURCE_ROW"].isna().any():

    raise ValueError(
        "Some source row references are missing."
    )


# --------------------------------------------------
# 14. SAVE STANDARDIZED DATA
# --------------------------------------------------

data.to_csv(
    OUTPUT_FILE,
    index=False
)


# --------------------------------------------------
# 15. CREATE SUMMARY REPORT
# --------------------------------------------------

summary = pd.DataFrame([
    {
        "METRIC": "MONTHLY_FILES_PROCESSED",
        "VALUE": len(files)
    },
    {
        "METRIC": "ORIGINAL_TRANSACTION_ROWS",
        "VALUE": original_rows
    },
    {
        "METRIC": "STANDARDIZED_TRANSACTION_ROWS",
        "VALUE": len(data)
    },
    {
        "METRIC": "EXISTING_PARTY_CODES",
        "VALUE": int(
            (data["PARTY_MATCH_STATUS"] == "EXISTING_CODE").sum()
        )
    },
    {
        "METRIC": "APPROVED_PARTY_MATCHES",
        "VALUE": int(
            (data["PARTY_MATCH_STATUS"] == "APPROVED_MATCH").sum()
        )
    },
    {
        "METRIC": "UNRESOLVED_PARTY_CODES",
        "VALUE": int(
            (data["PARTY_MATCH_STATUS"] == "UNRESOLVED").sum()
        )
    },
    {
        "METRIC": "FARMER_RECORDS",
        "VALUE": int(
            data["PARTY_CODE"].str.startswith("F").sum()
        )
    },
    {
        "METRIC": "BUYER_RECORDS",
        "VALUE": int(
            data["PARTY_CODE"].str.startswith("B").sum()
        )
    },
    {
        "METRIC": "BLANK_ANONYMOUS_CODES",
        "VALUE": int(
            (data["PARTY_CODE"] == "").sum()
        )
    }
])

summary.to_csv(
    SUMMARY_FILE,
    index=False
)


# --------------------------------------------------
# 16. FINAL OUTPUT
# --------------------------------------------------

print("\n----------------------------------")
print("STANDARDIZATION COMPLETED")
print("----------------------------------")

print("Monthly files processed:", len(files))
print("Original rows:", original_rows)
print("Standardized rows:", len(data))

print("\nParty match status:")
print(
    data["PARTY_MATCH_STATUS"]
    .value_counts()
)

print("\nQuantity unit:", "Qtl")

print("\nOutput files:")
print(OUTPUT_FILE)
print(SUMMARY_FILE)

print("\nPlease review unresolved party codes.")
