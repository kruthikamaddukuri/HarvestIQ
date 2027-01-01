-- Week 3: Monthly Stock Movement
-- Quantity in standardized CSV is already in quintals.
-- Desp is excluded pending client confirmation.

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

        CASE
            WHEN LOWER(TRIM(TYPE)) IN ('pur', 'purchase', 'kharid')
                THEN 'Purchase'
            WHEN LOWER(TRIM(TYPE)) IN ('sale')
                THEN 'Sale'
        END AS MOVEMENT,

        TRY_CAST(QTY AS DOUBLE) AS QTY_QTL

    FROM read_csv_auto(
        'data/clean/transactions_standardized.csv'
    )
),

valid AS (
    SELECT *
    FROM cleaned
    WHERE TXN_DATE_PARSED IS NOT NULL
      AND QTY_QTL > 0
      AND MOVEMENT IS NOT NULL
),

monthly AS (
    SELECT
        STRFTIME(TXN_DATE_PARSED, '%Y-%m') AS MONTH,

        SUM(CASE
            WHEN MOVEMENT = 'Purchase' THEN QTY_QTL
            ELSE 0
        END) AS PURCHASE_QTY_QTL,

        SUM(CASE
            WHEN MOVEMENT = 'Sale' THEN QTY_QTL
            ELSE 0
        END) AS SALE_QTY_QTL

    FROM valid
    GROUP BY MONTH
)

SELECT
    MONTH,
    ROUND(PURCHASE_QTY_QTL, 2) AS PURCHASE_QTY_QTL,
    ROUND(SALE_QTY_QTL, 2) AS SALE_QTY_QTL,
    ROUND(PURCHASE_QTY_QTL - SALE_QTY_QTL, 2)
        AS NET_MOVEMENT_QTL,

    ROUND(
        SUM(PURCHASE_QTY_QTL - SALE_QTY_QTL)
        OVER (ORDER BY MONTH),
        2
    ) AS CUMULATIVE_NET_MOVEMENT_QTL

FROM monthly
ORDER BY MONTH;
