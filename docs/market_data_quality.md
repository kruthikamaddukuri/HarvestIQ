# Market Data Quality Report

## 1. Data Source

Source: Agmarknet – Daily Price and Arrival Report
Commodity Group: Spices
Commodity: Turmeric
Requested Period: 01-12-2025 to 30-11-2026
Download Date: 01-01-2027
Price Unit: Rs./Quintal
Arrival Unit: Metric Tonnes

## 2. Dataset Overview

| Dataset | Records | First Date | Last Date | Markets |
|---|---:|---|---|---:|
| Tamil Nadu (Erode District) | 314 | 25-03-2026 | 30-11-2026 | 4 |
| Telangana (Nizamabad District) | 376 | 01-12-2025 | 30-11-2026 | 1 |
| Total | 690 | | | 5 |

## 3. Market-wise Records

### Tamil Nadu – Erode

| Market | Records |
|---|---:|
| Chithode RM | 49 |
| Erode RM | 133 |
| Perundurai RM | 123 |
| Thalavadi RM | 9 |

Variety: Other (314 records).

### Telangana – Nizamabad

| Market | Records |
|---|---:|
| Nizamabad APMC | 376 |

| Variety | Records |
|---|---:|
| Finger | 191 |
| Bulb | 185 |

## 4. Monthly Coverage

### Tamil Nadu – Erode

| Month | Records |
|---|---:|
| March 2026 | 10 |
| April 2026 | 47 |
| May 2026 | 48 |
| June 2026 | 41 |
| July 2026 | 47 |
| August 2026 | 32 |
| September 2026 | 29 |
| October 2026 | 30 |
| November 2026 | 30 |

Coverage limitation: No records for December 2025, January 2026 and February 2026. March coverage starts on 25 March 2026.

### Telangana – Nizamabad

| Month | Records |
|---|---:|
| December 2025 | 30 |
| January 2026 | 30 |
| February 2026 | 20 |
| March 2026 | 23 |
| April 2026 | 30 |
| May 2026 | 39 |
| June 2026 | 40 |
| July 2026 | 36 |
| August 2026 | 33 |
| September 2026 | 29 |
| October 2026 | 34 |
| November 2026 | 32 |

## 5. Data Quality Checks

| Validation | Tamil Nadu | Telangana |
|---|---:|---:|
| Total records | 314 | 376 |
| Missing modal prices | 0 | 0 |
| Invalid or zero modal prices | 0 | 0 |
| Missing arrival quantities | 0 | 0 |
| Duplicate market-date-variety groups | 0 | 0 |
| Price unit consistency | PASS | PASS |
| Arrival unit consistency | PASS | PASS |

## 6. Important Limitations

1. Erode data is incomplete for the requested 12-month period.
2. Erode records contain only the variety value Other. Finger and Bulb benchmarks cannot be separately identified from this dataset.
3. Nizamabad data contains separate Finger and Bulb records and covers all 12 requested months.
4. Missing Erode prices must not be estimated or filled with zero.
5. Market data should not be treated as proof of client transaction classification or stock quantities.
6. Holding gain calculations remain subject to benchmark suitability, FIFO inputs and pending business confirmations.

## 7. Privacy and File Handling

Raw market CSV files are retained locally under `data/market/`.

Raw source files are excluded from Git tracking. Only this documentation and approved derived outputs should be considered for version control.

## 8. Status

Market data collection: Completed for the two downloaded reports.

Data quality checks: Initial checks passed.

Erode benchmark coverage: Partial.

Nizamabad benchmark coverage: Full requested date range.

Final benchmark suitability and holding gain calculations: Pending further review and business-rule confirmation.
