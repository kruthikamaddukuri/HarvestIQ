import duckdb

con = duckdb.connect(
    "data/harvestiq.duckdb",
    read_only=True
)

print(con.execute("""
    SELECT status, COUNT(*)
    FROM row_classification
    GROUP BY status
""").fetchall())

print("\nSample set-aside records:")
print(con.execute("""
    SELECT source_row_id, status, reason
    FROM row_classification
    WHERE status = 'set aside'
    LIMIT 10
""").fetchall())

con.close()