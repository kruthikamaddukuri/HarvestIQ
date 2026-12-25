import duckdb

con = duckdb.connect(
    "data/harvestiq.duckdb",
    read_only=True
)

query = """
SELECT
    COUNT(*) FILTER (
        WHERE detail_count = 1
    ) AS identical_groups,

    COUNT(*) FILTER (
        WHERE detail_count > 1
    ) AS different_detail_groups

FROM (
    SELECT
        TXN_NO,
        COUNT(DISTINCT (
            TXN_DATE, TYPE, VARIETY, GRADE,
            QTY, UNIT, RATE, AMOUNT
        )) AS detail_count
    FROM raw_transactions
    GROUP BY TXN_NO
    HAVING COUNT(*) > 1
)
"""

print("DUPLICATE TYPE ANALYSIS")
print(con.execute(query).fetchall())

con.close()