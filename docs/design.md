
# HarvestIQ Phase 1
## Data Foundation and Market Analytics

| Document Information | Details |
|---|---|
| Client | Bhavani Turmeric Traders, Erode |
| Project Code | HarvestIQ |
| Release | 1.0 |
| Document Type | Technical Design Document |
| Document Version | 1.1 |
| Status | Draft – Pending Client Approval |
| Prepared By | Project Team, LogicVeda Technologies |
| Reference BRD | LV/DEL/BRD/2026-155, Version 1.0 |
| Date | 17 December 2026 |

---

## 1. Purpose

The purpose of this document is to describe the proposed technical design for HarvestIQ Phase 1: Data Foundation and Market Analytics.

The system will organize and validate the client's turmeric purchase and sales records, integrate public agricultural market data, and provide reliable business analytics related to purchasing performance, sales performance, stock holding, holding costs and buyer payment delays.

This document translates the business requirements defined in the Business Requirements Document (BRD) Version 1.0 into a proposed data processing, storage, validation and reporting design.

The design will be reviewed by the client before implementation proceeds beyond the first data slice.

## 2. Project Scope

### 2.1 In Scope

The following activities are included in HarvestIQ Release 1.0:

1. Loading all twelve monthly transaction files from December 2025 to November 2026.
2. Validating and cleaning the client's transaction records.
3. Collecting daily turmeric market prices and arrivals for Erode and Nizamabad.
4. Creating clean analytical tables using documented SQL.
5. Standardizing turmeric varieties, grades, transaction types, quantities and rates.
6. Calculating purchase prices, sale prices, stock levels, holding gains and buyer payment delays.
7. Separately reporting old-crop stock.
8. Developing a Streamlit dashboard.
9. Preparing a findings report of not more than six pages.
10. Preparing a data quality note documenting identified problems and their treatment.

### 2.2 Out of Scope

The following activities are excluded from Release 1.0:

1. Forecasting future turmeric prices or market arrivals. This is planned for Release 2.0.
2. GST returns, which are handled by the client's auditor.
3. Polishing cost by individual lot, as this information is not recorded in the available source data.

## 3. Business Requirements

### 3.1 Background and Business Problems

Bhavani Turmeric Traders is a family trading business based in Erode. The business purchases turmeric through regulated market auctions and directly from farmers, stores stock in its godown and sells to traders, exporters and masala companies.

The client has identified the following business problems:

1. Difficulty in comparing purchase prices with the Erode market price for the same turmeric type.
2. Lack of visibility into stock holding gains after deducting holding costs.
3. Finger and bulb turmeric records are mixed in the existing records.
4. Old-crop and new-crop records are not clearly separated.
5. Buyer payment delays are difficult to track.

### 3.2 Functional Requirements

| Requirement | Proposed System Function |
|---|---|
| Transaction Loading | Load all twelve monthly transaction files. |
| Row Reconciliation | Account for every input row as used as-is, used after correction, or excluded with an individual exclusion reason. |
| Data Validation | Perform column-level validation checks on every run. |
| Market Data Integration | Collect daily prices and arrivals for Erode and Nizamabad. |
| Data Standardization | Standardize transaction types, varieties, grades and units. |
| Analytical Tables | Create clean transaction, farmer, buyer, market, calendar and daily market data tables. |
| Purchase Analysis | Compare average purchase prices with Erode market prices. |
| Sales Analysis | Calculate average sale prices by buyer and turmeric type. |
| Payment Analysis | Calculate days from sale to payment, subject to availability of payment-date data. |
| Stock Analysis | Calculate month-end stock and holding gains by type. |
| Old-Crop Analysis | Display old-crop stock separately. |
| Dashboard | Present key business measures through a Streamlit dashboard. |
| Reporting | Generate findings and data quality reports. |

### 3.3 Expected Outcomes

The system should provide:

- A clean and validated view of the client's yearly transactions.
- A comparison of the client's purchases with relevant market prices.
- Visibility into holding gains after applicable costs.
- Clear information about buyer payment delays.
- Separate reporting of old-crop stock.
- Reproducible analytical outputs that can be reviewed by the client.

## 4. Data Flow

The proposed data flow describes how client transaction records and public market data will be collected, processed, validated, transformed and stored as clean analytical datasets.

### 4.1 Input Data Sources

| Source | Description |
|---|---|
| Client Transaction Data | Twelve monthly day-book exports from December 2025 to November 2026, provided in BTT_turmeric_book_Dec25_Nov26.zip. |
| Public Market Data | Daily turmeric prices and arrivals for Erode and Nizamabad from Agmarknet and documented supporting sources. |

### 4.2 Reference Documents

The following documents will guide system design and reporting:

| Document | Purpose |
|---|---|
| Business Requirements Document (BRD v1.0) | Defines business requirements, scope, business rules and acceptance criteria. |
| Client Report Formats | Provides the existing monthly stock and sales reporting format. |
| Public Market Data Guide | Defines public data collection, validation and documentation practices. |

### 4.3 Data Cleaning and Transformation Steps

The following processing steps are proposed:

1. Preserve all original raw client files without manual modification.
2. Load the twelve monthly transaction files programmatically.
3. Standardize transaction dates and transaction types.
4. Normalize variety descriptions into Finger and Bulb categories using the agreed rules; classify mixed Finger-Bulb lots as Bulb.
5. Standardize grades into Polished and Unpolished categories.
6. Convert quantities into quintals using documented unit conversion rules.
7. Convert per-kilogram rates into per-quintal rates where applicable.
8. Map New to 2025-26 and Old to 2024-25, preserving the original source labels.
9. Identify duplicate records and test rows; set aside confirmed duplicates and test rows with documented reasons.
10. Apply column-level validation checks during every processing run.
11. Record every row as used as-is, used after correction, or excluded, with an exclusion reason for every excluded row.
12. Collect and validate public market prices and arrivals.
13. Document public data sources, download dates, market-name mappings and missing dates.
14. Create clean analytical tables for reporting and analysis.

### 4.4 Output Tables

The proposed analytical data model will include:

| Table | Purpose |
|---|---|
| Transactions | Stores standardized purchase and sales transaction records. |
| Farmers | Stores coded farmer identifiers without exposing personal information. |
| Buyers | Stores buyer reference codes. |
| Markets | Stores market names and identifiers. |
| Calendar | Provides date, month and year reference information. |
| Daily Market Prices | Stores daily market prices and arrivals by market and available variety. |

Final table columns, relationships and validation rules will be confirmed before implementation.

### 4.5 Overall Data Flow

The proposed processing flow is:

```text
Raw Client Transaction Files
            +
    Public Market Data
            |
            v
  Data Loading and Source
        Preservation
            |
            v
 Data Cleaning and Standardization
            |
            v
 Data Validation and Row
      Reconciliation
            |
            v
   Clean Analytical Tables
            |
            v
   Business Measures and
        Analysis
            |
            v
  Streamlit Dashboard and
         Reports
```

## 5. Data Validation Design

The system will implement structured data validation to ensure that client transaction records and public market data are accurate, consistent and suitable for analysis.

### 5.1 Client Transaction Validation

| Validation Area | Proposed Check |
|---|---|
| Transaction Date | Validate date formats and identify invalid or missing dates. |
| Transaction Type | Standardize purchase and sales labels. |
| Turmeric Variety | Map known variations into Finger and Bulb categories using the agreed rules. Mixed Finger-Bulb lots must be classified as Bulb, the lower grade. |
| Grade | Standardize Polished and Unpolished descriptions. |
| Quantity | Validate quantity values and unit conversions. |
| Rate | Validate rate values and convert per-kilogram rates into per-quintal rates where required. |
| Crop Year | Map New to 2025-26 and Old to 2024-25. Preserve the original source value for traceability. |
| Curcumin | Use the CURCUMIN column value whenever it is populated. Use remarks only when the CURCUMIN column is blank. |
| Duplicates | Identify exact duplicate records and set them aside with reasons. |
| Test Records | Identify test rows and exclude them from analytical outputs with a documented exclusion reason. |
| Missing Values | Identify missing or incomplete fields for review. |

### 5.2 Public Market Data Validation

Public market data will be checked for:

1. Valid market names and documented market mappings.
2. One record per market, variety and day, where the source provides variety-level information.
3. Positive minimum, maximum and modal prices.
4. Minimum price not exceeding modal price.
5. Modal price not exceeding maximum price.
6. Prices expressed in rupees per quintal.
7. Arrival quantities with their corresponding units.
8. Duplicate market-date-variety records.
9. Missing market dates recorded separately.
10. Source and download-date documentation.

### 5.3 Row Reconciliation

Every row in every original client transaction file must be accounted for during processing. No source row may be silently dropped.

Each source row will receive one processing status:

- Used as-is: The row passes validation without requiring correction.
- Used after correction: The row is included after a documented correction or standardization.
- Excluded / Set aside: The row is not included in analytical outputs, and a specific exclusion reason is recorded.

The following counts will be maintained for every source file and processing batch:

| Metric | Definition |
|---|---|
| Input Rows | Total number of data rows received from the source file, excluding header rows. |
| Rows Used As-Is | Rows included without correction. |
| Rows Used After Correction | Rows included after documented correction or standardization. |
| Rows Used | Rows Used As-Is + Rows Used After Correction. |
| Rows Excluded | Rows set aside and not included in analytical outputs. |

The mandatory reconciliation formula is:

**Input Rows = Rows Used + Rows Excluded**

Every excluded row must have an individual exclusion reason, such as confirmed duplicate, test record, invalid transaction, or another documented reason.

The reconciliation report will include the source filename, processing batch ID, total input rows, rows used as-is, rows used after correction, total rows used, total rows excluded, and the count for each exclusion reason.

The reconciliation must show zero unexplained rows. The row counts will be retained in processing logs and the data quality report.

### 5.4 Validation Failure Handling

Mandatory validation checks will run during every processing run.

If a mandatory validation check fails, the pipeline will stop and display a clear error message. The issue will be recorded for investigation and corrected only through documented processing rules.

### 5.5 Data Quality Reporting

The data quality note will document:

- Input, used-as-is, used-after-correction, total used and excluded row counts for every source file.
- Each excluded row's reason and the count by exclusion reason.
- Problems identified in the source data.
- Corrections and standardization rules applied.
- Records set aside and their reasons.
- Number of rows affected by each problem.
- Monthly row-count reconciliation.
- Missing public market data dates.
- Public data source names and download dates.

## 6. Database Design

The system will use DuckDB over Parquet files to organize and query the cleaned transaction and public market datasets.

The following tables are proposed for the analytical data model.

### 6.1 Transactions Table

Purpose: Store standardized purchase and sales transaction records.

Proposed fields:

| Field | Description |
|---|---|
| Transaction ID | Unique transaction reference. |
| Source File | Original monthly source filename. |
| Source Row Number | Original row number within the source file. |
| Ingestion Batch ID | Identifier for the processing run. |
| Transaction Date | Standardized transaction date. |
| Transaction Type | Purchase or Sale. |
| Farmer Code | Coded farmer reference where applicable. |
| Buyer Code | Coded buyer reference where applicable. |
| Market ID | Reference to the relevant market, where available. |
| Variety | Finger or Bulb, applying the mixed-lot-to-Bulb rule. |
| Grade | Polished or Unpolished. |
| Quantity | Standardized quantity. |
| Quantity Unit | Standardized unit, quintal. |
| Rate | Standardized rate per quintal. |
| Crop Year | Standardized crop-year value: New = 2025-26; Old = 2024-25, where source labels are available. |
| Curcumin | Curcumin percentage; use the CURCUMIN column first and remarks only when that column is blank. |
| Record Status | `used_as_is`, `used_after_correction`, or `excluded`. |
| Correction Reason | Explanation of any applied correction or standardization. |
| Exclusion Reason | Mandatory reason for every excluded / set-aside source row. |

### 6.2 Farmers Table

Purpose: Maintain coded farmer references.

Proposed fields:

- Farmer Code
- Other required non-identifying reference attributes, if available.

Farmer names and mobile numbers must not appear in analytical outputs.

### 6.3 Buyers Table

Purpose: Maintain buyer reference information for sales analysis.

Proposed fields:

- Buyer Code
- Other required non-identifying reference attributes, if available.

### 6.4 Markets Table

Purpose: Maintain market reference information.

Proposed fields:

- Market ID
- Market Name
- Source Market Name
- Market Mapping Notes

### 6.5 Calendar Table

Purpose: Provide standardized date and time references for analytical grouping.

Proposed fields:

- Date
- Day
- Month
- Month Number
- Year
- Financial or crop-year reference, where required.

### 6.6 Daily Market Prices Table

Purpose: Store daily public market prices and arrivals.

Proposed fields:

- Market ID
- Date
- Commodity
- Variety or Grade, where supplied by the source
- Minimum Price
- Maximum Price
- Modal Price
- Arrival Quantity
- Arrival Unit
- Source Name
- Download Date

### 6.7 Core Data Dictionary

The following is a proposed minimum data dictionary for the transaction fact table. Final names and types will be confirmed against the actual source files before implementation.

| Field | Proposed Type | Definition / Rule |
|---|---|---|
| transaction_id | VARCHAR | Stable unique identifier generated by the pipeline. |
| source_file | VARCHAR | Original monthly source filename. |
| source_row_number | INTEGER | Original row number within the source file for traceability. |
| transaction_date | DATE | Parsed transaction date; invalid or missing values are flagged. |
| transaction_type | VARCHAR | Standardized value: Purchase or Sale. |
| farmer_code | VARCHAR | Coded farmer reference, where applicable; no farmer name or phone in analytical outputs. |
| buyer_code | VARCHAR | Coded buyer reference, where applicable. |
| market_id | VARCHAR | Mapped market reference, where available. |
| variety | VARCHAR | Standardized Finger or Bulb; mixed Finger-Bulb lots are classified as Bulb. |
| grade | VARCHAR | Standardized Polished or Unpolished, where available. |
| quantity_qtl | DECIMAL(12,3) | Quantity converted to quintals using documented unit rules. |
| rate_per_qtl | DECIMAL(12,2) | Rate standardized to rupees per quintal. |
| crop_year | VARCHAR | Standardized crop-year value; New = 2025-26 and Old = 2024-25, where source labels are available. |
| curcumin_pct | DECIMAL(6,2) | Curcumin percentage; source column takes priority, remarks are used only when the column is blank. |
| record_status | VARCHAR | used_as_is, used_after_correction, or excluded. |
| correction_reason | VARCHAR | Explanation of any correction or standardization. |
| exclusion_reason | VARCHAR | Mandatory explanation for every excluded source row; null for included rows. |
| ingestion_batch_id | VARCHAR | Identifier for the processing run that handled the row. |

The data dictionary is a proposal, not a claim that all fields are present in the supplied day-book exports. Fields not supported by source data will remain null or be omitted after profiling, with the decision documented.

### 6.8 Table Relationships

The proposed relationships are:

- Transactions are associated with dates through the Calendar table.
- Transactions reference Markets where market information is available.
- Farmer and buyer references are maintained using coded identifiers.
- Daily market prices are associated with the relevant market and date.
- Analytical queries will combine transaction records with the relevant calendar and market information.

The final schema and relationships will be confirmed during implementation and reviewed through the project repository.

Proposed key strategy:

- `transaction_id` will be the primary key of Transactions.
- `farmer_code`, `buyer_code` and `market_id` will be unique identifiers in their respective reference tables when those entities are available.
- `market_id` and `date` will identify the market/date relationship in Daily Market Prices; variety may be part of the key when the source provides variety-level rows.
- Transactions may contain nullable foreign-key references when the source does not identify a farmer, buyer or market.
- Referential-integrity checks will identify unmatched codes before analytical outputs are generated.

Physical SQL data types, constraints and indexes will be finalized after profiling the actual source files.

## 7. Business Measures and Calculation Rules

The system will calculate business measures to help the partners understand purchasing performance, sales performance, stock holding and buyer payment behaviour.

Each measure will be defined once and computed consistently.

### 7.1 Purchase Price Analysis

The system will:

- Calculate average purchase price per quintal.
- Group results by turmeric variety, grade and month.
- Compare Finger and Bulb purchase prices separately against their respective benchmarks.
- Use the Erode modal price for Finger where available as the market benchmark.
- Use a separately published Bulb modal price where available.
- If public data does not separate Finger and Bulb, use the Erode modal price as the Finger benchmark and 88% of that price as the Bulb benchmark.
- Never compare Finger and Bulb using the same benchmark price.

### 7.2 Sales Analysis

The system will:

- Calculate average sale price per quintal.
- Group sales by buyer and turmeric type.
- Present sales performance across available categories.

### 7.3 Buyer Payment Analysis

The system will:

- Calculate the number of days from sale to payment.
- Summarize payment delays by buyer.
- Present buyer payment delays for review.

The payment-date source and treatment of missing payment dates must be confirmed with the client before this measure is finalized. Records without a reliable payment date will be marked as unavailable and excluded from delay-day calculations; they will be counted and disclosed in the data quality note. No payment date will be inferred without an approved business rule.

### 7.4 Stock Analysis

Month-end stock will be calculated using purchases and sales records.

Stock will be presented separately for:

- Finger polished.
- Finger unpolished.
- Bulb polished.
- Bulb unpolished.

Old-crop stock will be shown separately.

The existing client report format will be used as a reference for monthly stock and sales reporting.

The proposed monthly reconciliation for each of the four stock categories is:

**Closing Stock = Opening Stock + Purchases − Sales**

The next month's opening stock should equal the previous month's closing stock. Any adjustment, transfer, loss or other stock movement not represented by purchase and sales entries must be identified and approved as a separate movement type; it must not be silently absorbed into the formula. The availability of such movement records must be confirmed during source profiling.

### 7.5 Holding Gain Analysis

The holding gain analysis will evaluate the value realized from selling stock compared with its reference market value at the time of purchase, after deducting applicable holding costs.

The proposed calculation structure is:

**Holding Gain = Sale Value − Purchase-Month Market Benchmark Value − Applicable Holding Costs**

The calculation will follow these rules:

1. Holding period is measured from the purchase month to the sale month.
2. FIFO (First In, First Out) will be applied within each turmeric type.
3. Finger turmeric will use the Erode modal price as its benchmark, where available.
4. Bulb turmeric will use its separately published market price where available.
5. If public market data does not separate Finger and Bulb, the Erode modal price will be used for Finger and 88% of that price will be used for Bulb.
6. Finger and Bulb stock must be valued and compared separately.
7. Mixed lots will be classified as Bulb.
8. Holding cost is ₹90 per quintal per month.
9. Polishing adds ₹150 per quintal once, where applicable.
10. New crop maps to 2025-26 and Old crop maps to 2024-25. Old-crop stock will be reported separately.

The treatment of purchase-month and sale-month counting, partial quantities, and polishing applicability will be documented and confirmed before final calculation implementation.

**Illustrative example only (not actual client data):** Assume 10 quintals of Finger turmeric are sold for ₹8,000 per quintal. Assume the purchase-month Erode modal benchmark was ₹7,500 per quintal, the approved holding duration is two chargeable months, and polishing applies once.

- Sale value = 10 × ₹8,000 = ₹80,000.
- Purchase-month benchmark value = 10 × ₹7,500 = ₹75,000.
- Holding cost = 10 × ₹90 × 2 = ₹1,800.
- Polishing cost = 10 × ₹150 = ₹1,500.
- Illustrative holding gain = ₹80,000 − ₹75,000 − ₹1,800 − ₹1,500 = **₹1,700**.

This example demonstrates the proposed calculation structure only. The chargeable-month convention, benchmark selection, FIFO lot allocation, partial-lot handling and polishing applicability require client confirmation before the calculation is treated as final.

### 7.6 Business Rules

| Rule | Description |
|---|---|
| Bag Conversion | One bag is approximately 70 kg unless otherwise stated. |
| Rate Conversion | A rate below 300 is treated as a per-kilogram rate. |
| Finger Benchmark | Erode modal price for Finger, where available. |
| Bulb Benchmark | Separately published Bulb modal price where available; otherwise 88% of the Erode modal price used for Finger. |
| Separate Price Comparison | Finger and Bulb must always be compared separately using their respective benchmarks. |
| Mixed Lots | Mixed Finger-Bulb lots are classified as Bulb, the lower grade. |
| Crop Year – New | New = 2025-26. |
| Crop Year – Old | Old = 2024-25. |
| Curcumin Priority | Use the CURCUMIN column value first. Use remarks only when the column is blank. |
| Holding Period | From purchase month to sale month using FIFO. |
| Holding Cost | ₹90 per quintal per month. |
| Polishing Cost | ₹150 per quintal, applied once. |
| Old Crop Reporting | Old-crop stock is reported separately. |

Exact calculation formulas, edge cases and unresolved rules will be documented in the project decision log.

## 8. Public Market Data Integration

### 8.1 Data Sources

The Public Market Data Guide identifies the following sources:

1. CEDA Agri Market Data – a cleaned copy of Agmarknet data and a convenient starting point for historical downloads.
2. Agmarknet Portal – original market reports useful for checking records and filling recent gaps.
3. Open Government Data Platform (data.gov.in) – supporting market price data for verification.

One primary source will be selected for the historical period. Other sources may be used to fill gaps or verify records.

The selected source, download date and processing method will be documented.

### 8.2 Data Requirements

The system will collect:

- Daily minimum wholesale price.
- Daily maximum wholesale price.
- Daily modal wholesale price.
- Daily arrivals.
- Turmeric market data for Erode and Nizamabad.

The required public data period starts on 1 December 2025 and continues to the latest available date.

### 8.3 Data Handling

- Preserve downloaded public data files exactly as received.
- Do not open and re-save raw public data in Excel.
- Record source names and download dates.
- Document market-name mappings.
- Record missing market dates separately.
- Check price and arrival units before analysis.
- Do not fill missing market data silently.
- If the previous trading day's price is used for comparison, document and count such cases.
- Record the exact steps required to reproduce public data collection.

### 8.4 Market Price Benchmark Application

Public market data will be checked to determine whether Finger and Bulb prices are reported separately.

- If separate Finger and Bulb prices are available, each variety will use its respective Erode modal benchmark.
- If the public data does not separate the varieties, the Erode modal price will be used as the Finger benchmark.
- In that case, the Bulb benchmark will be calculated as 88% of the Erode modal price.
- Finger and Bulb comparisons will always be presented separately.
- Mixed lots will be classified as Bulb.
- The source, market date, available variety information and benchmark calculation will be recorded.

The 88% Bulb benchmark is an agreed fallback rule, not a claim that the public source publishes a separate Bulb price.

### 8.5 Public Data Quality Documentation

The repository and data quality note will contain:

- Raw public data files or download scripts and checksums, where appropriate.
- Market-name mapping information.
- List of missing market dates.
- Source names and download dates.
- Description of any source differences or missing data.

## 9. Dashboard and Reporting Design

### 9.1 Dashboard

A Streamlit dashboard is proposed to present the following information:

1. Purchase prices compared with market prices by type.
2. Average sale prices by buyer and turmeric type.
3. Month-end stock by turmeric type.
4. Holding gains after applicable costs.
5. Buyer payment delays.
6. Weekly Erode arrivals alongside prices.

### 9.2 Reporting

The system will support:

- Monthly stock and sales reporting.
- Data quality reporting.
- A findings report of not more than six pages.

The monthly stock and sales report will follow the client's existing format, showing opening stock, purchases, sales, closing stock, average buying price and average selling price by type.

### 9.3 Performance and Usability

The dashboard should:

- Open in under five seconds on an ordinary laptop.
- Work on a phone screen.
- Present information in a clear and understandable manner.

The findings report should print cleanly on A4 paper.

## 10. Privacy and Security

The system will follow the privacy requirements defined in the BRD.

1. Raw client files will not be committed to version control.
2. Farmer names and mobile numbers will not appear in dashboards, reports, logs, screenshots or the repository.
3. Farmers will be identified using codes in analytical outputs.
4. Raw files will be kept separate from processed analytical outputs.
5. Code changes will be managed through reviewed pull requests.
6. Each team member will commit their own work using their own account.

Access to raw client files will be limited to authorized project members according to the team's approved working arrangements.

## 11. Testing and Reproducibility

The following practices will be followed:

1. Validation tests will be created for each defined data quality rule.
2. Tests will be created for each business measure.
3. Monthly transaction counts will be reconciled with source files.
4. Automated tests will run on every pull request.
5. The pipeline will be reproducible using one command.
6. Repeated runs on a clean machine should generate consistent analytical tables.
7. Raw input files will never be modified manually.
8. Corrections will be implemented through documented code rules with reasons.
9. Dashboard performance will be checked against the target of under five seconds on an ordinary laptop.

## 12. Acceptance Test Approach

The following proposed checks will be used to demonstrate that the main Release 1.0 requirements are met. Exact test fixtures and expected totals will be established after the source files are profiled.

| ID | Requirement | Proposed Acceptance Check | Expected Evidence |
|---|---|---|---|
| AT-01 | Monthly ingestion | Process all twelve supplied monthly files. | Run log listing each file and its input row count. |
| AT-02 | Row reconciliation | Reconcile input rows to rows used as-is, rows used after correction and rows excluded; record an exclusion reason for every excluded row. | Per-file reconciliation report with zero unexplained rows and exclusion counts by reason. |
| AT-03 | Unit standardization | Test known kg/bag and rate conversion examples against approved rules. | Automated test results and documented conversion rules. |
| AT-04 | Data validation | Introduce invalid dates, non-positive quantities and invalid price ranges in test data. | Expected validation failures and issue records. |
| AT-05 | Market data | Check price ordering, units, duplicates and missing dates. | Market data quality report and source log. |
| AT-06 | Stock reporting | Reconcile opening stock, purchases, sales and closing stock for each category. | Monthly stock reconciliation output. |
| AT-07 | Holding gain | Verify a sample calculation against an approved worked example and FIFO allocation. | Calculation test output signed off on agreed rules. |
| AT-08 | Payment delays | Calculate sale-to-payment days only where valid payment dates exist. | Buyer summary plus count of unavailable dates. |
| AT-09 | Privacy | Inspect generated reports, dashboard outputs, logs and repository changes for farmer names and phone numbers. | Privacy review checklist. |
| AT-10 | Reproducibility | Run the pipeline from a clean environment using the documented command. | Successful run log and consistent output checks. |
| AT-11 | Dashboard usability | Check dashboard load time and phone-screen layout. | Recorded performance result and visual review. |
| AT-12 | Reporting | Compare monthly output fields with the client report format and confirm findings report length. | Sample monthly report and findings report of no more than six pages. |
| AT-13 | Confirmed client rules | Test mixed-lot classification, New/Old crop mapping, curcumin source priority and separate Finger/Bulb benchmark calculations. | Automated test results and documented application of all confirmed client rules. |

Acceptance evidence will be reviewed with the project team and client. Thresholds and any exceptions will be agreed before final sign-off.

## 13. Technology Architecture

The proposed technology stack for HarvestIQ Release 1.0 is:

| Technology | Purpose |
|---|---|
| Python 3.11 or later | Data processing and pipeline development. |
| DuckDB | Data querying and analytical processing. |
| Parquet | Structured data storage. |
| Pandas or Polars | Data cleaning and transformation. |
| Pandera or Great Expectations | Data validation. |
| Streamlit | Interactive dashboard. |
| Docker | Reproducible application environment. |
| GitHub Actions | Automated testing and workflow checks. |

Forecasting tools such as scikit-learn, statsmodels, LightGBM and MLflow are planned for Release 2.0 and are not required for Release 1.0.

## 14. Open Points and Client Clarifications

The following questions require confirmation before the related implementation decisions are finalized:

| No. | Open Point | Responsible Contact | Due / Timing |
|---|---|---|---|
| 1 | Where buyer payment dates are recorded and how missing payment dates should be treated. | Client contact / Accounts | To be confirmed |
| 2 | Confirm the intended analytical use and benchmark role of Nizamabad market data in Release 1.0, since the current purchase comparison rules use Erode modal prices. | Client / Project Lead | Before market analysis build |

### 14.1 Confirmed Client Clarifications

The following rules were confirmed by the client in the Client Portal review response:

1. Finger and Bulb turmeric must be priced and compared separately.
2. When public market data does not distinguish Finger and Bulb, use the Erode modal price for Finger and 88% of that price for Bulb.
3. Mixed lots must be classified as Bulb.
4. New crop maps to 2025-26 and Old crop maps to 2024-25.
5. The CURCUMIN column takes priority; remarks are used only when the column is blank.
6. Every input row must be accounted for, including used rows, excluded rows and the reason for each exclusion.

These confirmed rules will be applied consistently in data validation, standardization, market comparison and reporting.

Any open point not resolved by its due date will be included in the Friday status note.

## 15. Implementation Dependencies and Approval

### 15.1 Implementation Dependencies

Implementation depends on:

- Availability of the twelve monthly client transaction files.
- Availability of public market data for the required markets and period.
- Agreement on data standardization and unresolved business rules.
- Confirmation of the proposed data model and validation approach.
- Written client approval of this design document before work proceeds beyond the first data slice.

### 15.2 Approval and Sign-off

This design document is submitted for review and written approval.

Implementation beyond the first data slice will remain paused until client approval or written confirmation is received.

**For Bhavani Turmeric Traders**

Name: Karthikeyan S

Designation: Partner

Approval Status: Pending

Signature: __________________________

Date: ______________________________

**For LogicVeda Technologies**

Name: ______________________________

Designation: Team Lead, Project Team

Approval Status: Pending

Signature: __________________________

Date: ______________________________

---

---

## 16. Team Responsibilities

The following table defines the roles and responsibilities of the team members working on the HarvestIQ project.

| No. | Team Member | Assigned Area | Responsibilities |
|---|---|---|---|
| 1 | Priyanka Patil | Data Loading | Loading client files and preparing data for processing. |
| 2 | Kashish Dhiman | Data Validation | Validating data quality and identifying missing or duplicate records. |
| 3 | Kruthika Maddukuri | Market Analysis | Analysing Erode market prices and processing market data. |
| 4 | Sowjanya Samanthula | Dashboard | Developing dashboards and presenting analytical insights. |

## Document Control

| Item | Details |
|---|---|
| Document | HarvestIQ Phase 1 – Technical Design Document |
| Version | 1.1 – Revised for Client Review |
| Status | Revised – Pending Client Approval |
| Repository Location | docs/design.md |
| Last Updated | 17 December 2026 |
