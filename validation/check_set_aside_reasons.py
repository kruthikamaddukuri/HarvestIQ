import duckdb

con = duckdb.connect(
    "data/harvestiq.duckdb",
    read_only=True
)

result = con.execute("""
    SELECT COUNT(*)
    FROM set_aside_reasons
    WHERE reason IS NULL OR TRIM(reason) = ''
""").fetchone()[0]

print("Records with missing reasons:", result)

con.close()