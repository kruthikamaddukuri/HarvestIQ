import duckdb

con = duckdb.connect(
    "data/harvestiq.duckdb",
    read_only=True
)

query = """
SELECT
    COUNT(*) AS total_raw_rows,
    COUNT(rc.source_row_id) AS classified_rows,
    COUNT(*) - COUNT(rc.source_row_id) AS missing_classifications
FROM raw_transactions r
LEFT JOIN row_classification rc
ON r.TXN_NO = rc.source_row_id
"""

print(con.execute(query).df().to_string(index=False))
con.close()