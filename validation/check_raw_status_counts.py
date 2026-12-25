import duckdb

con = duckdb.connect(
    "data/harvestiq.duckdb",
    read_only=True
)

results = con.execute("""
    SELECT
        COALESCE(NULLIF(TRIM(status), ''), 'blank') AS status,
        COUNT(*) AS total
    FROM raw_transactions
    GROUP BY 1
    ORDER BY 1
""").fetchall()

print("RAW STATUS SUMMARY")
for status, count in results:
    print(f"{status}: {count}")

print(
    "Total rows:",
    con.execute("SELECT COUNT(*) FROM raw_transactions").fetchone()[0]
)

con.close()