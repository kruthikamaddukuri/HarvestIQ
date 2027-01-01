-- Week 3: Average Purchase Price
-- Source: standardized transactions CSV
-- Quantity is already in quintals.

WITH cleaned AS (
    SELECT
        COALESCE(
            TRY_STRPTIME(TRIM(TXN_DATE), '%d-%m-%Y'),
            TRY_STRPTIME(TRIM(TXN_DATE), '%d-%b-%y'),
            TRY_STRPTIME(TRIM(TXN_DATE), '%Y-%m-%d'),
            TRY_STRPTIME(TRIM(TXN_DATE), '%d/%m/%y'),
            TRY_STRPTIME(TRIM(TXN_DATE), '%d-%m-%y'),
            TRY_STRPTIME(TRIM(TXN_DATE), '%d/%m/%Y')
        ) AS TXN_DATE_PARSED,
        VARIETY,
        GRADE,
        TRY_CAST(QTY AS DOUBLE) AS QTY_QTL,
        TRY_CAST(AMOUNT AS DOUBLE) AS AMOUNT
    FROM read_csv_auto(
        'data/clean/transactions_standardized.csv'
    )
    WHERE LOWER(TRIM(TYPE)) IN ('pur', 'purchase', 'kharid')
)

SELECT
    STRFTIME(TXN_DATE_PARSED, '%Y-%m') AS MONTH,
    VARIETY,
    GRADE,
    COUNT(*) AS TRANSACTION_COUNT,
    SUM(QTY_QTL) AS TOTAL_QTY_QTL,
    SUM(AMOUNT) AS TOTAL_PURCHASE_AMOUNT,
    ROUND(
        SUM(AMOUNT) / NULLIF(SUM(QTY_QTL), 0),
        2
    ) AS AVG_PURCHASE_PRICE_PER_QTL
FROM cleaned
WHERE TXN_DATE_PARSED IS NOT NULL
  AND QTY_QTL > 0
  AND AMOUNT > 0
GROUP BY MONTH, VARIETY, GRADE
ORDER BY MONTH, VARIETY, GRADE;