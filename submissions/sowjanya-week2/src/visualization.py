from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = BASE_DIR / "reports"
VISUAL_DIR = BASE_DIR / "visuals"

VISUAL_DIR.mkdir(exist_ok=True)

file = REPORT_DIR / "monthly_analysis.csv"
df = pd.read_csv(file)

# Monthly quantity graph
plt.figure(figsize=(10, 5))
plt.bar(df["MONTH"], df["TOTAL_QUANTITY"])
plt.title("Monthly Turmeric Quantity")
plt.xlabel("Month")
plt.ylabel("Total Quantity")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(VISUAL_DIR / "monthly_quantity.png")
plt.close()

# Monthly average rate graph
plt.figure(figsize=(10, 5))
plt.plot(
    df["MONTH"],
    df["WEIGHTED_AVERAGE_RATE"],
    marker="o"
)
plt.title("Monthly Weighted Average Turmeric Rate")
plt.xlabel("Month")
plt.ylabel("Average Rate")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(VISUAL_DIR / "monthly_average_rate.png")
plt.close()

# Monthly transaction amount graph
plt.figure(figsize=(10, 5))
plt.bar(df["MONTH"], df["TOTAL_AMOUNT"])
plt.title("Monthly Turmeric Transaction Amount")
plt.xlabel("Month")
plt.ylabel("Total Amount")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(VISUAL_DIR / "monthly_amount.png")
plt.close()

print("SUCCESS: All three graphs created.")