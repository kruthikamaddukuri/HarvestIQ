import pandas as pd
import glob
from pathlib import Path

df = pd.concat(
    [pd.read_csv(f) for f in glob.glob("data/*.csv")],
    ignore_index=True
)

df["TYPE"] = df["TYPE"].astype(str).str.strip()
df = df[df["TYPE"].isin(["PUR", "Purchase", "Kharid", "SALE", "Sale"])].copy()

s = df["TXN_DATE"].astype("string").str.strip()
iso = s.str.match(r"^\d{4}-\d{2}-\d{2}$")
dates = pd.Series(pd.NaT, index=df.index, dtype="datetime64[ns]")
dates.loc[iso] = pd.to_datetime(s[iso], format="%Y-%m-%d", errors="coerce")
dates.loc[~iso] = pd.to_datetime(s[~iso], format="mixed", dayfirst=True, errors="coerce")
df["TXN_DATE"] = dates

df["QTY"] = pd.to_numeric(df["QTY"], errors="coerce")
unit = df["UNIT"].astype(str).str.strip().str.lower()

df["QTY_QTL"] = df["QTY"].where(unit.eq("qtl"), df["QTY"] / 100)
df.loc[unit.eq("bags"), "QTY_QTL"] = df.loc[unit.eq("bags"), "QTY"] * 0.7

df = df.dropna(subset=["TXN_DATE", "QTY_QTL"])
df = df[df["QTY_QTL"] > 0]

df["MONTH"] = df["TXN_DATE"].dt.to_period("M").astype(str)
df["MOVEMENT"] = df["TYPE"].map({
    "PUR": "Purchase",
    "Purchase": "Purchase",
    "Kharid": "Purchase",
    "SALE": "Sale",
    "Sale": "Sale"
})

report = (
    df.pivot_table(
        index="MONTH",
        columns="MOVEMENT",
        values="QTY_QTL",
        aggfunc="sum",
        fill_value=0
    )
    .reset_index()
)

for col in ["Purchase", "Sale"]:
    if col not in report.columns:
        report[col] = 0

report["NET_MOVEMENT_QTL"] = report["Purchase"] - report["Sale"]
report["CUMULATIVE_NET_MOVEMENT_QTL"] = report["NET_MOVEMENT_QTL"].cumsum()

report = report.rename(columns={
    "Purchase": "PURCHASE_QTY_QTL",
    "Sale": "SALE_QTY_QTL"
})

out = Path("outputs/measures")
out.mkdir(parents=True, exist_ok=True)

report.to_csv(out / "monthly_stock_movement_preliminary.csv", index=False)

print("Monthly Stock Movement report created.")
print("Opening stock: NOT PROVIDED")
print("Closing stock: NOT CALCULATED")
print("Saved: outputs/measures/monthly_stock_movement_preliminary.csv")
print("\nReport:")
print(report.round(2).to_string(index=False))
