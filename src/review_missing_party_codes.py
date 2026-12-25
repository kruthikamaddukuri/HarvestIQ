
from pathlib import Path
import pandas as pd
import re

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw" / "monthly"
OUTPUT_DIR = BASE_DIR / "data" / "restricted"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def normalize(value):
    if pd.isna(value):
        return ""
    return re.sub(r"\s+", " ", str(value).strip()).casefold()


def normalize_mobile(value):
    if pd.isna(value):
        return ""

    value = str(value).strip()

    if value.endswith(".0"):
        value = value[:-2]

    return re.sub(r"\D", "", value)


def get_role(value):
    value = normalize(value)

    if value in ["purchase", "kharid", "pur"]:
        return "F"

    if value in ["sale", "desp"]:
        return "B"

    raise ValueError("Unknown transaction type found. Review source data.")


# 1. Read original monthly files

frames = []

for file in sorted(RAW_DIR.glob("*.csv")):
    df = pd.read_csv(file, dtype=str)
    df.columns = df.columns.str.strip().str.upper()

    df["SOURCE_FILE"] = file.name
    df["SOURCE_ROW"] = range(2, len(df) + 2)

    frames.append(df)

if not frames:
    raise FileNotFoundError(
        f"No monthly CSV files found in {RAW_DIR}"
    )

data = pd.concat(frames, ignore_index=True)

# 2. Normalize matching fields

data["ROLE"] = data["TYPE"].apply(get_role)
data["NORMALIZED_NAME"] = data["PARTY_NAME"].apply(normalize)
data["NORMALIZED_MOBILE"] = data["MOBILE"].apply(
    normalize_mobile
)
data["NORMALIZED_CODE"] = data["PARTY_CODE"].apply(normalize)

# 3. Separate known and missing party codes

missing = data[data["NORMALIZED_CODE"].eq("")].copy()
known = data[data["NORMALIZED_CODE"].ne("")].copy()

# Preserve the original code for the suggested mapping

code_lookup = (
    known.drop_duplicates("NORMALIZED_CODE")
    .set_index("NORMALIZED_CODE")["PARTY_CODE"]
    .to_dict()
)

# 4. Build strong matching keys:
# Role + normalized name + normalized mobile

known_with_mobile = known[
    known["NORMALIZED_MOBILE"].ne("")
].copy()

strong_mapping = (
    known_with_mobile.groupby(
        ["ROLE", "NORMALIZED_NAME", "NORMALIZED_MOBILE"]
    )["NORMALIZED_CODE"]
    .apply(lambda x: sorted(set(x)))
    .to_dict()
)

# 5. Build weaker name-and-role matching keys

name_mapping = (
    known.groupby(["ROLE", "NORMALIZED_NAME"])["NORMALIZED_CODE"]
    .apply(lambda x: sorted(set(x)))
    .to_dict()
)


def classify(row):

    role = row["ROLE"]
    name = row["NORMALIZED_NAME"]
    mobile = row["NORMALIZED_MOBILE"]

    if not name:
        return (
            "MISSING_NAME",
            "",
            "IDENTITY_UNKNOWN"
        )

    # Strong match: name + mobile + role

    if mobile:
        key = (role, name, mobile)
        codes = strong_mapping.get(key, [])

        if len(codes) == 1:
            return (
                "EXACT_NAME_MOBILE_ROLE_UNIQUE_CODE",
                codes[0],
                "VERIFY_BEFORE_ASSIGNING"
            )

        if len(codes) > 1:
            return (
                "EXACT_MATCH_MULTIPLE_CODES",
                ",".join(codes),
                "MANUAL_INVESTIGATION_REQUIRED"
            )

    # Weaker match: name + role only

    codes = name_mapping.get((role, name), [])

    if len(codes) == 1:
        return (
            "NAME_ROLE_ONLY_UNIQUE_CODE",
            codes[0],
            "MANUAL_VERIFICATION_REQUIRED"
        )

    if len(codes) > 1:
        return (
            "NAME_ROLE_MULTIPLE_CODES",
            ",".join(codes),
            "MANUAL_INVESTIGATION_REQUIRED"
        )

    return (
        "NO_EXISTING_CODE_MATCH",
        "",
        "NEW_IDENTITY_REVIEW_REQUIRED"
    )


# 6. Classify all missing-code records

results = missing.apply(classify, axis=1)

missing["MATCH_STATUS"] = [x[0] for x in results]
missing["POSSIBLE_ORIGINAL_CODES"] = [
    x[1] for x in results
]
missing["RESOLUTION"] = [x[2] for x in results]

# 7. Create privacy-conscious review report

review_columns = [
    "TXN_NO",
    "TYPE",
    "ROLE",
    "SOURCE_FILE",
    "SOURCE_ROW",
    "MATCH_STATUS",
    "POSSIBLE_ORIGINAL_CODES",
    "RESOLUTION"
]

review = missing[review_columns].copy()

output = OUTPUT_DIR / "missing_party_match_review_INTERNAL.csv"

review.to_csv(output, index=False)

# 8. Print summary only (no personal information)

print("\nPARTY CODE MATCHING COMPLETED")
print("--------------------------------")

print("Total transactions:", len(data))
print("Known party-code records:", len(known))
print("Missing party-code records:", len(missing))

print("\nMatching results:")
print(missing["MATCH_STATUS"].value_counts().to_string())

print("\nResolution summary:")
print(missing["RESOLUTION"].value_counts().to_string())

print("\nInternal review report saved:")
print(output.name)
