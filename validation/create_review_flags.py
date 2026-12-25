import duckdb

con = duckdb.connect(
    "data/harvestiq.duckdb",
    read_only=True
)

query = """
SELECT
    rowid AS source_row_id,
    TXN_DATE,
    TYPE,
    VARIETY,
    GRADE,
    QTY,
    UNIT,
    RATE,
    AMOUNT,
    MARKET,

    CASE
        WHEN MARKET IS NULL OR TRIM(MARKET) = ''
        THEN 'Missing MARKET'
        ELSE ''
    END AS market_flag,

    CASE
        WHEN TXN_NO IN (
            SELECT TXN_NO
            FROM raw_transactions
            GROUP BY TXN_NO
            HAVING COUNT(*) > 1
        )
        THEN 'Repeated transaction number'
        ELSE ''
    END AS duplicate_flag,

    CASE
        WHEN ABS(
            TRY_CAST(QTY AS DOUBLE) *
            TRY_CAST(RATE AS DOUBLE) -
            TRY_CAST(AMOUNT AS DOUBLE)
        ) > 1
        THEN 'Amount mismatch candidate'
        ELSE ''
    END AS amount_flag

FROM raw_transactions
ORDER BY rowid
"""

df = con.execute(query).df()

df.to_csv(
    "reports/week2_review_flags.csv",
    index=False
)

print("Review flags report created!")
print("Total records:", len(df))
print("\nFlag summary:")

for column in ["market_flag", "duplicate_flag", "amount_flag"]:
    print(f"{column}: {(df[column] != '').sum()}")

con.close()