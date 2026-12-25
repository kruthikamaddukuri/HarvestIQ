import duckdb

con = duckdb.connect(
    "data/harvestiq.duckdb",
    read_only=True
)

query = """
SELECT
    COUNT(*) AS total_missing_market,
    COUNT(DISTINCT TYPE) AS transaction_types,
    COUNT(DISTINCT VARIETY) AS varieties,
    COUNT(DISTINCT UNIT) AS units
FROM raw_transactions
WHERE MARKET IS NULL OR TRIM(MARKET) = ''
"""

print("MISSING MARKET ANALYSIS")
print(con.execute(query).fetchall())

con.close()