SELECT
    COALESCE(NULLIF(TRIM(status), ''), 'blank') AS status,
    COUNT(*) AS total
FROM raw_transactions
GROUP BY 1
ORDER BY 1;