# HarvestIQ Phase 1 - Data Validation Rules

## 1. Purpose

This document defines the data validation rules for monthly transaction files received from Bhavani Turmeric Traders, Erode.

The purpose is to validate transaction data, identify missing and inconsistent values, detect duplicate and possible test records, document corrections and exclusions, and account for every input row.

The validation framework is based on the Bhavani Turmeric Traders BRD v1.0, approved project design, and the observed structure of the twelve monthly source files.

## 2. Validation Objectives

The validation process aims to:

- Validate all 18 columns in the source files.
- Identify missing and invalid values.
- Detect exact duplicate records.
- Identify possible test and sample records.
- Check transaction dates, quantities, units and rates.
- Apply confirmed client business rules.
- Record corrections and exclusions with reasons.
- Protect confidential party information.
- Generate validation reports for every monthly file.
- Reconcile all input rows with their processing status.

## 3. Input Data and Schema

The source dataset contains twelve monthly CSV files covering December 2025 to November 2026.

The observed source schema contains 18 columns:

1. TXN_DATE
2. TYPE
3. TXN_NO
4. PARTY_CODE
5. PARTY_NAME
6. MOBILE
7. VILLAGE
8. VARIETY
9. GRADE
10. QTY
11. UNIT
12. RATE
13. AMOUNT
14. CROP_YEAR
15. CURCUMIN
16. MARKET
17. PAY_DATE
18. REMARKS

All twelve source files have been processed by the central validation pipeline.

## 4. Column-Level Validation Rules

| Column | Validation rule | Action |
|---|---|---|
| TXN_DATE | Must contain a valid transaction date and must not be blank. | Flag invalid dates. |
| TYPE | Must identify the transaction type. | Flag unrecognised values. |
| TXN_NO | Transaction identifier must be present. | Flag missing or repeated identifiers. |
| PARTY_CODE | Check party code when available. | Flag missing values for review. |
| PARTY_NAME | Check whether party information is available. | Protect personal information in reports. |
| MOBILE | Check mobile format when provided. | Flag invalid values and redact in reports. |
| VILLAGE | Check village information when provided. | Flag missing values for review. |
| VARIETY | Identify Finger, Bulb or Mixed categories. | Standardise known variations and flag unclear values. |
| GRADE | Check grade information. | Standardise known variations and flag unclear values. |
| QTY | Must be numeric and greater than zero. | Flag invalid quantities. |
| UNIT | Check recognised units such as Bags, Qtl and Kg. | Flag unrecognised units. |
| RATE | Must be numeric and positive. | Flag invalid or unusual rates. |
| AMOUNT | Must be numeric and positive. | Flag invalid amounts. |
| CROP_YEAR | Check crop-year information against agreed mapping. | Flag missing or unclear values. |
| CURCUMIN | Must be numeric when a numeric value is supplied. | Review unclear values. |
| MARKET | Check market or transaction source when provided. | Flag missing values for review. |
| PAY_DATE | Check payment date when provided. | Flag invalid dates. |
| REMARKS | Preserve additional transaction information. | Review unclear descriptions. |

### 4.1 General Checks

The validation process checks:

- Missing values.
- Blank and whitespace-only values.
- Expected column names.
- Missing columns.
- Extra columns.
- Data types.
- Numeric values where applicable.
- Unrecognised text values.

A missing required column must be reported as a failure.

### 4.2 Missing Value Classification

The initial implementation uses two groups.

**Required fields:**

- TXN_NO
- TXN_DATE
- TYPE
- VARIETY
- GRADE
- QTY
- UNIT
- RATE
- AMOUNT

**Optional or review fields:**

- PARTY_CODE
- PARTY_NAME
- MOBILE
- VILLAGE
- MARKET
- PAY_DATE
- REMARKS
- CROP_YEAR
- CURCUMIN

Missing required values are marked FAIL.

Missing optional values are marked REVIEW rather than automatically treated as errors.

This classification is provisional and must be confirmed against transaction-specific business requirements.

## 5. Business Rule Validation

### 5.1 Variety Rules

- Finger and Bulb must be treated as separate varieties.
- Mixed lots must be treated as Bulb according to the client rule.
- Known source variations must be mapped to standard categories.
- Finger and Bulb prices must not be compared using the same benchmark when separate prices are available.
- If public market data does not distinguish Finger and Bulb:
  - Finger benchmark = Erode modal price.
  - Bulb benchmark = 88% of Erode modal price.

### 5.2 Grade Rules

- Standardise grades into Polished and Unpolished categories.
- Known variations such as Pol, P, Raw and UP must be mapped according to the approved mapping.
- Unrecognised values must be flagged for review.

### 5.3 Crop-Year Rules

- New crop = 2025-26.
- Old crop = 2024-25.
- Crop-year classification must follow the client's confirmed mapping.
- Old crop records must remain separately identifiable.
- Missing crop-year values must be reviewed.

### 5.4 Curcumin Rules

- The CURCUMIN column takes priority over remarks.
- Remarks should be used to identify curcumin information only when CURCUMIN is blank.
- Values extracted from remarks must be documented.
- Unclear descriptions such as "high" must not be converted into numeric values without an approved interpretation.

### 5.5 Quantity and Unit Rules

- Standardise quantities into quintals.
- One quintal = 100 kg.
- One bag = 70 kg unless the source record states otherwise.
- Recognised units include Bags, Qtl and Kg.
- Unit conversions must be documented.
- Original quantities and units must remain traceable.

### 5.6 Rate Rules

- Rate must be numeric and positive.
- A rate under Rs. 300 is treated as a per-kg rate according to the client's rule.
- Rate basis must be checked before conversion.
- Per-kg rates must be converted to per-quintal rates using the documented conversion rule.
- Unusual rates must be flagged rather than silently corrected.

## 6. Duplicate Validation

### 6.1 Exact Duplicate Checks

The current duplicate validation module:

- Identifies records where all column values match another record.
- Creates a separate duplicate records report.
- Records the source file and original source row number.
- Assigns a duplicate group ID.
- Records duplicate group size.
- Provides the reason for identification.
- Marks records as PENDING_MANUAL_REVIEW.
- Redacts party names and mobile numbers.

Exact duplicate detection does not automatically confirm that a transaction should be excluded.

### 6.2 Potential Duplicate Checks

Potential duplicates should be identified separately by comparing relevant transaction fields, including:

- TXN_DATE
- TYPE
- VARIETY
- GRADE
- QTY
- UNIT
- RATE

Records with similar transaction details require manual review.

Potential duplicate detection is not yet implemented.

## 7. Test Record Validation

Possible test-related keywords include:

- test
- testing
- sample
- demo
- dummy
- training
- trial
- placeholder
- mock
- fake

The test record validation module:

- Searches text columns for configured keywords.
- Does not scan PARTY_NAME and MOBILE.
- Records matched keywords.
- Records matched source columns.
- Preserves source row numbers.
- Provides an exclusion reason for review.
- Marks candidates as PENDING_MANUAL_CONFIRMATION.
- Redacts sensitive fields.

Keyword detection alone is not sufficient evidence for exclusion.

The latest pipeline execution detected zero candidates across the twelve input files. This means no configured keywords were detected; it does not independently prove that no test records exist.

## 8. Row Reconciliation

Every source row must be accounted for.

Allowed statuses:

- used_as_is
- used_after_correction
- excluded
- pending_review

The reconciliation register contains:

- Source file name.
- Source row number.
- Record status.
- Correction details.
- Exclusion reason.
- Review notes.
- Validation issue.

### 8.1 Mandatory Reason Checks

- Every used_after_correction row must contain correction details.
- Every excluded row must contain an exclusion reason.
- Unresolved records must remain pending_review.
- No record should be silently deleted or ignored.

### 8.2 Reconciliation Formula

After manual review is complete:

Total Input Rows = Used as-is + Used after correction + Excluded

Reconciliation status must be PASS only when every input row has a valid final status and all counts match.

The current pipeline creates an initial reconciliation register. All records remain pending_review until manually classified.

## 9. Validation Reports

The pipeline generates the following reports:

1. file_summary.csv
2. column_validation_report.csv
3. missing_values_report.csv
4. duplicate_summary.csv
5. duplicate_records.csv
6. test_records_summary.csv
7. test_record_candidates.csv
8. row_reconciliation.csv
9. reconciliation_summary.csv

Reports are saved in:

outputs/validation/

Validation results are generated when the central pipeline runs.

The reports must be checked before being shared to ensure personal information is not exposed.

## 10. Data Privacy

- Party names and mobile numbers must not appear in shared validation reports.
- Sensitive fields must be redacted in duplicate and test candidate reports.
- Raw client data must not be uploaded to GitHub.
- Confidential data must not be committed.
- Original source files must remain unchanged.
- Generated reports must be checked for sensitive information before sharing.

## 11. Error Handling

The validation process must:

- Identify unreadable files.
- Report missing required columns.
- Report invalid values.
- Distinguish errors from warnings and review items.
- Preserve original source data.
- Avoid silently dropping records.
- Record processing errors.
- Stop further processing when a required validation condition fails.

### 11.1 Fail-Stop Verification

The central pipeline was tested using a temporary CSV file with a missing required column (REMARKS).

Observed result:

- The file was identified as FAIL.
- The missing column