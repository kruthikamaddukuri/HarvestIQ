import duckdb

con = duckdb.connect(
    "data/harvestiq.duckdb",
    read_only=True
)

query = """
SELECT
    r.rowid AS source_row_id,
    r.TXN_DATE,
    r.TYPE,
    r.VARIETY,
    r.GRADE,
    r.QTY,
    r.UNIT,
    r.RATE,
    r.AMOUNT,
    r.MARKET,
    rc.status,
    rc.reason
FROM raw_transactions r
JOIN row_classification rc
    ON r.rowid = rc.source_row_id
ORDER BY r.rowid
"""

df = con.execute(query).df()

df.to_csv(
    "reports/week2_review_sheet.csv",
    index=False
)

print("Review sheet created successfully!")
print("Total records:", len(df))
print("Customer names and mobile numbers were excluded.")

con.close()