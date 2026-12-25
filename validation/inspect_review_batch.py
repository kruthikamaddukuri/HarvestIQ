import pandas as pd

df = pd.read_csv("reports/week2_review_sheet.csv")

print("FIRST 20 RECORDS – REVIEW")
print(df.head(20).to_string(index=False))

print("\nTotal records:", len(df))
print("Current status:", df["status"].value_counts().to_dict())