import duckdb

con = duckdb.connect(
    "data/harvestiq.duckdb",
    read_only=True
)

query = """
SELECT
    UNIT,
    COUNT(*) AS total_rows,
    COUNT(*) FILTER (
        WHERE ABS(
            TRY_CAST(QTY AS DOUBLE) *
            TRY_CAST(RATE AS DOUBLE) -
            TRY_CAST(AMOUNT AS DOUBLE)
        ) > 1
    ) AS mismatch_rows
FROM raw_transactions
GROUP BY UNIT
ORDER BY UNIT
"""

print(con.execute(query).df().to_string(index=False))
con.close()