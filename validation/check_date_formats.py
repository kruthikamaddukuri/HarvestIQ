import duckdb

con = duckdb.connect(
    "data/harvestiq.duckdb",
    read_only=True
)

query = """
SELECT
    CASE
        WHEN regexp_matches(
            TRIM(CAST(TXN_DATE AS VARCHAR)),
            '^[0-9]{4}-[0-9]{2}-[0-9]{2}$'
        ) THEN 'YYYY-MM-DD'

        WHEN regexp_matches(
            TRIM(CAST(TXN_DATE AS VARCHAR)),
            '^[0-9]{1,2}-[0-9]{2}-[0-9]{4}$'
        ) THEN 'D-MM-YYYY or DD-MM-YYYY'

        WHEN regexp_matches(
            TRIM(CAST(TXN_DATE AS VARCHAR)),
            '^[0-9]{2}/[0-9]{2}/[0-9]{2,4}$'
        ) THEN 'DD/MM/YY or DD/MM/YYYY'

        WHEN regexp_matches(
            TRIM(CAST(TXN_DATE AS VARCHAR)),
            '^[0-9]{1,2}-[A-Za-z]{3}-[0-9]{2,4}$'
        ) THEN 'D-Mon-YY or DD-Mon-YY'

        ELSE 'Other format'
    END AS date_format,
    COUNT(*) AS total
FROM raw_transactions
GROUP BY 1
ORDER BY total DESC
"""

print(con.execute(query).df().to_string(index=False))

con.close()