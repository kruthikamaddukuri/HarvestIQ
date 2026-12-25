import duckdb

con = duckdb.connect("data/harvestiq.duckdb", read_only=True)

query = """
SELECT
    COUNT(*) FILTER (WHERE TRY_CAST(QTY AS DOUBLE) <= 0) AS invalid_qty,
    COUNT(*) FILTER (WHERE TRY_CAST(RATE AS DOUBLE) <= 0) AS invalid_rate,
    COUNT(*) FILTER (WHERE TRY_CAST(AMOUNT AS DOUBLE) <= 0) AS invalid_amount,
    COUNT(*) FILTER (WHERE QTY IS NOT NULL AND TRY_CAST(QTY AS DOUBLE) IS NULL) AS invalid_qty_conversion,
    COUNT(*) FILTER (WHERE RATE IS NOT NULL AND TRY_CAST(RATE AS DOUBLE) IS NULL) AS invalid_rate_conversion,
    COUNT(*) FILTER (WHERE AMOUNT IS NOT NULL AND TRY_CAST(AMOUNT AS DOUBLE) IS NULL) AS invalid_amount_conversion
FROM raw_transactions
"""

print(con.execute(query).df().to_string(index=False))
con.close()
