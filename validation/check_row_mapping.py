import duckdb

con = duckdb.connect(
    "data/harvestiq.duckdb",
    read_only=True
)

query = """
SELECT
    COUNT(*) AS total_raw_rows,
    COUNT(rc.source_row_id) AS matched_rows,
    COUNT(*) FILTER (
        WHERE rc.source_row_id IS NULL
    ) AS missing_classifications
FROM raw_transactions r
LEFT JOIN row_classification rc
    ON r.rowid = rc.source_row_id
"""

print(con.execute(query).fetchall())

con.close()