import duckdb

con = duckdb.connect(
    "data/harvestiq.duckdb",
    read_only=True
)

query = """
SELECT
    COUNT(*) AS total_rows,
    COUNT(*) FILTER (
        WHERE ABS(
            TRY_CAST(QTY AS DOUBLE) *
            TRY_CAST(RATE AS DOUBLE) -
            TRY_CAST(AMOUNT AS DOUBLE)
        ) > 1
    ) AS mismatch_rows
FROM raw_transactions
"""

print(con.execute(query).df().to_string(index=False))
con.close()