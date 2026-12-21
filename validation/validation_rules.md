# HarvestIQ Phase 1 – Data Validation Rules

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

The following checks are implemented in the current validation framework for all 18 source columns.

| Column | Implemented validation check | Current action |
|---|---|---|
| TXN_DATE | Checks date values against supported date formats. | Invalid dates are marked FAIL. |
| TYPE | Checks text field completeness. | Missing required values are marked FAIL. |
| TXN_NO | Checks transaction identifier completeness. | Missing required values are marked FAIL. |
| PARTY_CODE | Checks text values and blank entries. | Blank values are marked REVIEW. |
| PARTY_NAME | Checks text field completeness. | Missing values are flagged according to required-field rules. |
| MOBILE | Checks observed mobile number formats. | Observed 11-digit values are marked REVIEW pending prefix confirmation. |
| VILLAGE | Checks text values and blank entries. | Blank values are marked REVIEW. |
| VARIETY | Checks text field completeness. | Missing required values are marked FAIL. |
| GRADE | Checks text field completeness. | Missing required values are marked FAIL. |
| QTY | Checks numeric values. | Non-numeric values are marked FAIL; negative values are marked REVIEW. Zero is currently allowed. |
| UNIT | Checks values against the accepted unit list. | Unrecognised units are marked REVIEW. |
| RATE | Checks numeric values. | Non-numeric values are marked FAIL; negative values are marked REVIEW. Zero is currently allowed. |
| AMOUNT | Checks numeric values. | Non-numeric values are marked FAIL; negative values are marked REVIEW. Zero is currently allowed. |
| CROP_YEAR | Checks recognised crop-year labels and formats. | Year-only 2026 values are marked REVIEW pending confirmation. |
| CURCUMIN | Checks numeric, percentage and descriptive values. | Unclear or unsupported values are marked REVIEW. |
| MARKET | Checks text values and blank entries. | Blank values are marked REVIEW. |
| PAY_DATE | Checks supported date formats. | Invalid dates are marked REVIEW; blank payment dates are allowed. |
| REMARKS | Checks text values and blank entries. | Blank values are marked REVIEW. |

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

### 4.3 Validation Status Definitions

The validation framework uses the following statuses:

- PASS: The configured validation check passed.
- REVIEW: The value requires manual or business confirmation.
- FAIL: A required validation condition failed.
- ERROR: A processing or file-reading error occurred.

A REVIEW result does not automatically mean that the source value is incorrect.

## 5. Business Rule Validation

### 5.1 Variety Rules

- Finger and Bulb must be treated as separate varieties.
- Mixed lots must be treated as Bulb according to the client rule.
- Known source variations must be mapped to standard categories.
- Finger and Bulb prices must not be compared using the same benchmark when separate prices are available.
- If public market data does not distinguish Finger and Bulb:
  - Finger benchmark = Erode modal price.
  - Bulb benchmark = 88% of Erode modal price.

**Implementation status:** Business rules documented. Full variety standardisation and business-rule enforcement remain subject to implementation and verification.

### 5.2 Grade Rules

- Standardise grades into Polished and Unpolished categories.
- Known variations such as Pol, P, Raw and UP must be mapped according to the approved mapping.
- Unrecognised values must be flagged for review.

**Implementation status:** Text completeness checks are implemented. Full grade standardisation is pending.

### 5.3 Crop-Year Rules

- New crop = 2025-26.
- Old crop = 2024-25.
- Crop-year classification must follow the client's confirmed mapping.
- Old crop records must remain separately identifiable.
- Missing crop-year values must be reviewed.

**Implementation status:** Recognised labels are checked. Year-only 2026 values remain REVIEW pending business confirmation.

### 5.4 Curcumin Rules

- The CURCUMIN column takes priority over remarks.
- Remarks should be used to identify curcumin information only when CURCUMIN is blank.
- Values extracted from remarks must be documented.
- Unclear descriptions such as "high" must not be converted into numeric values without an approved interpretation.

**Implementation status:** Numeric, percentage and descriptive values are checked. Extraction from remarks and approved interpretation of descriptive values require further implementation or confirmation.

### 5.5 Quantity and Unit Rules

- Standardise quantities into quintals.
- One quintal = 100 kg.
- One bag = 70 kg unless the source record states otherwise.
- Recognised units include Bags, Qtl and Kg.
- Unit conversions must be documented.
- Original quantities and units must remain traceable.

**Implementation status:** Numeric quantity and accepted-unit checks are implemented. Full quantity standardisation and conversion are pending.

### 5.6 Rate Rules

- Rate must be numeric and positive according to the client business rule.
- A rate under Rs. 300 is treated as a per-kg rate according to the client's rule.
- Rate basis must be checked before conversion.
- Per-kg rates must be converted to per-quintal rates using the documented conversion rule.
- Unusual rates must be flagged rather than silently corrected.

**Implementation status:** Numeric validation is implemented. Negative values are marked REVIEW and zero is currently allowed. Rate-basis interpretation and conversion are pending.

### 5.7 Amount Rules

- Amount must be numeric.
- Invalid numeric values must be flagged.
- Negative values are marked REVIEW by the current implementation.
- Zero is currently allowed.
- Any business-specific amount validation must be confirmed before enforcement.

**Implementation status:** Numeric validation is implemented. Further business-rule checks are pending.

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

**Latest verification:**

- Duplicate groups identified: 46.
- Flagged records: 101.
- Extra duplicate occurrences: 51.
- Groups containing two records: 45.
- Group containing three records: 1.
- All flagged records remain PENDING_MANUAL_REVIEW.

No duplicate records were automatically deleted.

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

The latest pipeline execution detected zero candidates across the twelve input files.

This means no configured keywords were detected; it does not independently prove that no test records exist.

**Latest verification:**

- Files scanned: 12.
- Total rows scanned: 2,476.
- Test candidates detected: 0.
- Confirmed test records: 0.
- All monthly summaries report NO_CANDIDATES_FOUND.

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

**Latest verification:**

- Total input rows: 2,476.
- Used as-is: 0.
- Used after correction: 0.
- Excluded: 0.
- Pending review: 2,476.
- Invalid status rows: 0.
- Missing correction details: 0.
- Missing exclusion reasons: 0.

Final manual reconciliation is pending.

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

### 9.1 Latest Report Verification

All nine report files were generated and successfully read.

| Report | Rows | Columns |
|---|---:|---:|
| file_summary.csv | 12 | 5 |
| column_validation_report.csv | 216 | 5 |
| missing_values_report.csv | 216 | 10 |
| duplicate_summary.csv | 12 | 7 |
| duplicate_records.csv | 101 | 24 |
| test_records_summary.csv | 12 | 5 |
| test_record_candidates.csv | 0 | 24 |
| row_reconciliation.csv | 2,476 | 7 |
| reconciliation_summary.csv | 12 | 11 |

Total reports generated: 9.

### 9.2 Column Validation Results

- Total column checks: 216.
- PASS results: 144.
- REVIEW results: 72.
- FAIL results: 0.

All 18 columns have a validation result for each of the twelve monthly files.

### 9.3 Missing Value Results

- Total checks: 216.
- PASS results: 120.
- REVIEW results: 96.
- FAIL results: 0.

Missing optional values remain REVIEW and are not silently corrected.

## 10. Data Privacy

- Party names and mobile numbers must not appear in shared validation reports.
- Sensitive fields must be redacted in duplicate and test candidate reports.
- Raw client data must not be uploaded to GitHub.
- Confidential data must not be committed.
- Original source files must remain unchanged.
- Generated reports must be checked for sensitive information before sharing.

### 10.1 Privacy Verification

The duplicate records report was inspected.

Observed values:

- PARTY_NAME: [REDACTED]
- MOBILE: [REDACTED]

Privacy redaction was successfully verified for the duplicate report.

The test-record module also includes sensitive-field redaction. Its empty candidate report currently contains no candidate records.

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
- The missing column was reported.
- Further processing for the invalid file was stopped.
- Reports for completed checks were saved.
- The temporary test file was removed.
- The pipeline was run again with the twelve original monthly files.
- All twelve original files passed the required checks.

The fail-stop behaviour was successfully tested.

## 12. Central Validation Pipeline

The central validation pipeline is executed using:

python validation/validation_data.py

The pipeline performs the following steps for each input file:

1. Finds supported input files.
2. Reads file information.
3. Runs column-level validation.
4. Runs missing-value validation.
5. Runs duplicate validation.
6. Runs test-record validation.
7. Creates the row reconciliation register.
8. Saves validation reports.
9. Displays the final pipeline status.

The pipeline stops further processing of a file when a required column validation or required missing-value check fails.

### 12.1 Latest Pipeline Execution

Latest successful execution results:

- Input files found: 12.
- Files processed: 12.
- Total input rows: 2,476.
- Expected columns per file: 18.
- Required checks: No failures.
- Validation reports generated: 9.
- Pipeline status: CENTRAL VALIDATION PIPELINE COMPLETED.

The pipeline completion status indicates that required automated checks passed. It does not indicate that all REVIEW items or manual reconciliation tasks are complete.

## 13. Implementation Status and Pending Work

### 13.1 Implemented and Verified

- Twelve monthly source files loaded.
- Eighteen-column schema checked.
- Column-level results generated for every file.
- Missing-value checks executed.
- Numeric and date validation executed.
- Exact duplicate detection implemented.
- Duplicate records and reasons generated.
- Test-record keyword detection implemented.
- Row reconciliation register generated.
- Reconciliation summary generated.
- Sensitive fields redacted in duplicate reports.
- Nine output reports generated.
- Central validation pipeline executed successfully.
- Fail-stop behaviour tested.
- Git changes committed on the feature/data-validation branch.

### 13.2 Implemented but Requiring Business Confirmation

- Required and optional field classification.
- Observed 11-digit mobile number convention.
- Year-only 2026 crop-year interpretation.
- Transaction-specific missing-value requirements.
- Interpretation of descriptive curcumin values.
- Quantity, rate and amount business rules.

### 13.3 Pending Implementation or Review

- Potential duplicate detection.
- Full variety standardisation.
- Full grade standardisation.
- Quantity and unit conversion.
- Rate-basis conversion.
- Curcumin extraction from remarks.
- Final manual review of exact duplicate groups.
- Manual classification of reconciliation rows.
- Final privacy verification before sharing reports.
- Final code review and team approval.

### 13.4 Current Reconciliation Status

All 2,476 input rows remain pending_review.

No row has been automatically excluded or marked as used.

Final reconciliation must be completed only after the relevant records have been reviewed and supported decisions have been documented.

## 14. Git and Version Control

The validation work is maintained on the feature branch:

feature/data-validation

The latest implementation commit:

Commit ID: dba92c5

Commit message:

feat: improve data validation pipeline and reports

The following files were included in the commit:

- validation/column_validation.py
- validation/duplicate_validation.py
- validation/missing_values.py
- validation/row_reconciliation.py
- validation/test_records_validation.py
- validation/validation_data.py
- validation/validation_rules.md

The raw client data and generated validation reports are excluded from version control through .gitignore.

The working tree was verified as clean after the commit.

## 15. Final Acceptance Checklist

- [x] Twelve monthly source files loaded.
- [x] All 18 source columns checked.
- [x] Validation result generated for every column on every file.
- [x] Missing-value report generated.
- [x] Exact duplicate report generated with reasons.
- [x] Test-record candidate report generated with headers and reasons when candidates exist.
- [x] Row reconciliation register generated.
- [x] Reconciliation summary generated.
- [x] Nine report files verified.
- [x] Fail-stop behaviour tested.
- [x] Sensitive information redaction checked in duplicate report.
- [ ] Business confirmation of provisional validation rules.
- [ ] Potential duplicate detection implemented.
- [ ] Manual review of duplicate records completed.
- [ ] All 2,476 rows manually reconciled.
- [ ] Final privacy review completed.
- [ ] Final team review and approval received.

**Current overall status:** The initial automated data-loading and validation framework has been implemented and successfully tested. Manual reconciliation, business-rule confirmation, and remaining review items are still pending.

The task should be marked fully complete only after the outstanding acceptance items have been addressed and approved.
