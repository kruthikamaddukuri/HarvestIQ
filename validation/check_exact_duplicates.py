import duckdb

con = duckdb.connect(
    "data/harvestiq.duckdb",
    read_only=True
)

query = """
SELECT
    COUNT(*) AS duplicate_groups,
    SUM(row_count - 1) AS extra_rows
FROM (
    SELECT
        TXN_NO,
        TXN_DATE,
        TYPE,
        PARTY_CODE,
        VARIETY,
        GRADE,
        QTY,
        UNIT,
        RATE,
        AMOUNT,
        MARKET,
        COUNT(*) AS row_count
    FROM raw_transactions
    GROUP BY ALL
    HAVING COUNT(*) > 1
)
"""

print(con.execute(query).df().to_string(index=False))
con.close()