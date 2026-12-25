import duckdb

con = duckdb.connect(
    "data/harvestiq.duckdb",
    read_only=True
)

queries = {
    "Total records": "SELECT COUNT(*) FROM raw_transactions",

    "Pending records": """
        SELECT COUNT(*)
        FROM row_classification
        WHERE status = 'pending'
    """,

    "Missing MARKET": """
        SELECT COUNT(*)
        FROM raw_transactions
        WHERE MARKET IS NULL OR TRIM(MARKET) = ''
    """,

    "Missing dates": """
        SELECT COUNT(*)
        FROM raw_transactions
        WHERE TXN_DATE IS NULL OR TRIM(TXN_DATE) = ''
    """,

    "Duplicate transaction numbers": """
        SELECT COUNT(*)
        FROM (
            SELECT TXN_NO
            FROM raw_transactions
            GROUP BY TXN_NO
            HAVING COUNT(*) > 1
        )
    """
}

print("HARVESTIQ – REVIEW SUMMARY")
print("-" * 35)

for label, query in queries.items():
    result = con.execute(query).fetchone()[0]
    print(f"{label}: {result}")

con.close()