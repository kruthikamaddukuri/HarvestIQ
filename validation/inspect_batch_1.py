import pandas as pd

df = pd.read_csv("reports/week2_review_batches.csv")

batch = df[df["batch_number"] == 1]

print("BATCH 1 REVIEW")
print("Total records:", len(batch))

columns = [
    "source_row_id",
    "TXN_DATE",
    "TYPE",
    "VARIETY",
    "GRADE",
    "QTY",
    "UNIT",
    "RATE",
    "AMOUNT",
    "MARKET",
    "market_flag",
    "duplicate_flag",
    "amount_flag"
]

print(batch[columns].to_string(index=False))