-- Week 3: Buyer Payment Delay
-- Payment delay is calculated in calendar days.

WITH parsed AS (
    SELECT
        PARTY_CODE,
        COALESCE(
            TRY_STRPTIME(TRIM(TXN_DATE), '%d-%m-%Y'),
            TRY_STRPTIME(TRIM(TXN_DATE), '%d-%b-%y'),
            TRY_STRPTIME(TRIM(TXN_DATE), '%Y-%m-%d'),
            TRY_STRPTIME(TRIM(TXN_DATE), '%d/%m/%y'),
            TRY_STRPTIME(TRIM(TXN_DATE), '%d-%m-%y'),
            TRY_STRPTIME(TRIM(TXN_DATE), '%d/%m/%Y')
        ) AS SALE_DATE,
        COALESCE(
            TRY_STRPTIME(TRIM(PAY_DATE), '%d-%m-%Y'),
            TRY_STRPTIME(TRIM(PAY_DATE), '%d-%b-%y'),
            TRY_STRPTIME(TRIM(PAY_DATE), '%Y-%m-%d'),
            TRY_STRPTIME(TRIM(PAY_DATE), '%d/%m/%y'),
            TRY_STRPTIME(TRIM(PAY_DATE), '%d-%m-%y'),
            TRY_STRPTIME(TRIM(PAY_DATE), '%d/%m/%Y')
        ) AS PAYMENT_DATE
    FROM read_csv_auto(
        'data/clean/transactions_standardized.csv'
    )
    WHERE TRIM(TYPE) IN ('SALE', 'Sale')
),

valid AS (
    SELECT
        PARTY_CODE,
        DATE_DIFF('day', SALE_DATE, PAYMENT_DATE)
            AS PAYMENT_DELAY_DAYS
    FROM parsed
    WHERE SALE_DATE IS NOT NULL
      AND PAYMENT_DATE IS NOT NULL
      AND PARTY_CODE IS NOT NULL
      AND TRIM(PARTY_CODE) <> ''
      AND DATE_DIFF('day', SALE_DATE, PAYMENT_DATE) >= 0
)

SELECT
    PARTY_CODE,
    COUNT(*) AS PAID_TRANSACTION_COUNT,
    ROUND(AVG(PAYMENT_DELAY_DAYS), 2)
        AS AVG_PAYMENT_DELAY_DAYS,
    MEDIAN(PAYMENT_DELAY_DAYS)
        AS MEDIAN_PAYMENT_DELAY_DAYS,
    MAX(PAYMENT_DELAY_DAYS)
        AS MAX_PAYMENT_DELAY_DAYS
FROM valid
GROUP BY PARTY_CODE
ORDER BY PARTY_CODE;
