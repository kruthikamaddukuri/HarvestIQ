import duckdb

con = duckdb.connect(
    "data/harvestiq.duckdb",
    read_only=True
)

query = """
SELECT
    COUNT(*) AS total_records,
    COUNT(*) FILTER (
        WHERE ABS(
            TRY_CAST(QTY AS DOUBLE) *
            TRY_CAST(RATE AS DOUBLE) -
            TRY_CAST(AMOUNT AS DOUBLE)
        ) > 1
    ) AS mismatch_candidates
FROM raw_transactions
"""

print("AMOUNT VALIDATION")
print(con.execute(query).fetchall())

con.close()