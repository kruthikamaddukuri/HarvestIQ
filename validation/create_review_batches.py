import pandas as pd

df = pd.read_csv("reports/week2_review_flags.csv")

df["batch_number"] = (
    df["source_row_id"] // 100 + 1
)

df.to_csv(
    "reports/week2_review_batches.csv",
    index=False
)

print("Review batches created!")
print("Total records:", len(df))
print("Number of batches:", df["batch_number"].nunique())

print("\nRecords per batch:")
print(df.groupby("batch_number").size().to_string())