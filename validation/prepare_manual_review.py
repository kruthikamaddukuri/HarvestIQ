
import pandas as pd
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--batch", type=int, required=True)
args = parser.parse_args()

batch_number = args.batch

df = pd.read_csv("reports/week2_review_batches.csv")

df = df[df["batch_number"] == batch_number].copy()

if df.empty:
    print(f"No records found for Batch {batch_number}")
    raise SystemExit

df["review_decision"] = ""
df["correction_details"] = ""
df["reason"] = ""
df["review_notes"] = ""

output_file = f"reports/batch_{batch_number}_manual_review.csv"

df.to_csv(output_file, index=False)

print("Manual review sheet created!")
print("Batch:", batch_number)
print("Records:", len(df))
print("Decisions assigned: 0")
print("Saved:", output_file)
