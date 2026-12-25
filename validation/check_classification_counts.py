import duckdb

con = duckdb.connect(
    "data/harvestiq.duckdb",
    read_only=True
)

result = con.execute("""
    SELECT
        COUNT(*) AS total_rows,
        COUNT(*) FILTER (
            WHERE r.status = ''
        ) AS blank_raw_status,
        COUNT(*) FILTER (
            WHERE rc.status = 'pending'
        ) AS pending_classifications,
        COUNT(*) FILTER (
            WHERE rc.status = 'set aside'
        ) AS set_aside_classifications
    FROM raw_transactions r
    JOIN row_classification rc
    ON r.rowid = rc.source_row_id
""").fetchone()

print("Total rows:", result[0])
print("Blank raw status:", result[1])
print("Pending classifications:", result[2])
print("Set-aside classifications:", result[3])

con.close()