import duckdb
from pathlib import Path

DB_PATH = Path("data/harvestiq.duckdb")

con = duckdb.connect(str(DB_PATH))

columns = con.execute(
    "DESCRIBE raw_transactions"
).fetchdf()["column_name"].tolist()

if "status" not in columns:
    con.execute("""
        ALTER TABLE raw_transactions
        ADD COLUMN status VARCHAR DEFAULT ''
    """)
    print("Status column added successfully!")
else:
    print("Status column already exists!")

total_rows = con.execute(
    "SELECT COUNT(*) FROM raw_transactions"
).fetchone()[0]

blank_rows = con.execute(
    "SELECT COUNT(*) FROM raw_transactions WHERE status = ''"
).fetchone()[0]

print("Total rows:", total_rows)
print("Blank status rows:", blank_rows)

con.close()