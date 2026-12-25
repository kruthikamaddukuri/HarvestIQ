import duckdb

con = duckdb.connect(
    "data/harvestiq.duckdb",
    read_only=True
)

query = """
SELECT
    COUNT(*) AS duplicate_groups,
    SUM(record_count) AS records_in_groups
FROM (
    SELECT TXN_NO, COUNT(*) AS record_count
    FROM raw_transactions
    GROUP BY TXN_NO
    HAVING COUNT(*) > 1
)
"""

print("DUPLICATE ANALYSIS")
print(con.execute(query).fetchall())

con.close()