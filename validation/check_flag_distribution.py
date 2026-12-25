import pandas as pd

df = pd.read_csv("reports/week2_review_flags.csv")

flag_columns = [
    "market_flag",
    "duplicate_flag",
    "amount_flag"
]

df[flag_columns] = df[flag_columns].fillna("")

df["flag_count"] = (
    df[flag_columns].ne("").sum(axis=1)
)

print("CORRECTED REVIEW FLAG DISTRIBUTION")
print(df["flag_count"].value_counts().sort_index().to_string())

print("\nTotal records:", len(df))