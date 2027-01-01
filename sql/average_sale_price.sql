-- Week 3: Average Sale Price
-- Source: standardized transactions CSV
-- Quantity is already standardized to quintals.

WITH cleaned AS (
    SELECT
        PARTY_CODE,
        VARIETY,
        COALESCE(
            TRY_STRPTIME(TRIM(TXN_DATE), '%d-%m-%Y'),
            TRY_STRPTIME(TRIM(TXN_DATE), '%d-%b-%y'),
            TRY_STRPTIME(TRIM(TXN_DATE), '%Y-%m-%d'),
            TRY_STRPTIME(TRIM(TXN_DATE), '%d/%m/%y'),
            TRY_STRPTIME(TRIM(TXN_DATE), '%d-%m-%y'),
            TRY_STRPTIME(TRIM(TXN_DATE), '%d/%m/%Y')
        ) AS TXN_DATE_PARSED,
        TRY_CAST(QTY AS DOUBLE) AS QTY_QTL,
        TRY_CAST(RATE AS DOUBLE) AS RATE,
        TRY_CAST(AMOUNT AS DOUBLE) AS AMOUNT
    FROM read_csv_auto(
        'data/clean/transactions_standardized.csv'
    )
    WHERE LOWER(TRIM(TYPE)) IN ('sale')
),

checked AS (
    SELECT *,
        CASE
            WHEN RATE < 300 THEN QTY_QTL * 100 * RATE
            ELSE QTY_QTL * RATE
        END AS EXPECTED_AMOUNT
    FROM cleaned
),

valid AS (
    SELECT *,
        CASE
            WHEN EXPECTED_AMOUNT IS NULL OR EXPECTED_AMOUNT <= 0
                THEN 1
            WHEN AMOUNT / EXPECTED_AMOUNT NOT BETWEEN 0.95 AND 1.05
                THEN 1
            ELSE 0
        END AS AMOUNT_REVIEW
    FROM checked
    WHERE PARTY_CODE IS NOT NULL
      AND TXN_DATE_PARSED IS NOT NULL
      AND QTY_QTL > 0
      AND AMOUNT > 0
)

SELECT
    PARTY_CODE,
    VARIETY,
    COUNT(*) AS TRANSACTION_COUNT,
    SUM(QTY_QTL) AS TOTAL_QTY_QTL,
    SUM(AMOUNT) AS TOTAL_SALE_AMOUNT,
    SUM(AMOUNT_REVIEW) AS AMOUNT_REVIEW_COUNT,
    ROUND(
        SUM(AMOUNT) / NULLIF(SUM(QTY_QTL), 0),
        2
    ) AS AVG_SALE_PRICE_PER_QTL
FROM valid
GROUP BY PARTY_CODE, VARIETY
ORDER BY PARTY_CODE, VARIETY;
