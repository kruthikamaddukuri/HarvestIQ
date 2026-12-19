
# HarvestIQ Phase 1 - Data Validation Rules

## 1. Purpose

This document defines the validation rules for the monthly transaction files received from Bhavani Turmeric Traders, Erode.

The purpose is to ensure that all transaction data is checked, errors are identified, corrections are documented, and every input row is accounted for before the data is used for analysis.

## 2. Validation Objectives

The validation process aims to:

- Check every column in the monthly transaction files.
- Identify missing, invalid and inconsistent values.
- Detect duplicate and test records.
- Check transaction dates and crop-year information.
- Validate quantities, units and rates.
- Apply the client's confirmed business rules.
- Record every correction and exclusion with a reason.
- Protect personal information in logs and reports.
- Produce a validation result for every monthly file.

## 3. Validation Approach

Each monthly transaction file will be checked before it is used for analysis.

The validation process will follow these steps:

1. Read the original monthly file.
2. Record the total number of input rows.
3. Check the required columns and their values.
4. Identify missing and invalid records.
5. Detect duplicate and test records.
6. Apply only documented corrections.
7. Assign a status to every input row.
8. Record the reason for every excluded row.
9. Generate a validation report.
10. Reconcile the final row counts with the original file.

Every input row must receive one of the following statuses:

- `used_as_is`
- `used_after_correction`
- `excluded`

## 4. Validation Rules

The following rules will be applied to every column in the monthly transaction files.

| Column Name | Validation Rule | Action if Invalid |
|---|---|---|
| TXN_DATE | Must contain a valid date and must not be empty. | Exclude if unusable; record reason. |
| TYPE | Must contain a recognised transaction type, such as Purchase or Sale. | Exclude if transaction type cannot be identified. |
| PARTY_NAME | Must not be empty for records where party identification is required. | Flag or exclude if required information is missing. |
| MOBILE | Check the format when a mobile number is provided. Do not expose the number in logs or reports. | Flag invalid value; protect personal information. |
| VARIETY | Must identify the turmeric variety. Supported categories include Finger, Bulb and Mixed. | Flag missing or unrecognised values. |
| GRADE | Check that the value is recorded in an accepted format when provided. | Flag missing or inconsistent values. |
| QTY | Must be numeric and greater than zero. | Exclude if quantity is unusable. |
| UNIT | Must contain a recognised quantity unit. | Correct only when the conversion is clear; otherwise exclude. |
| RATE | Must be numeric and greater than zero. Check the rate against the client's business rules. | Flag invalid or unusual rates. |
| CROP_YEAR | Must follow the agreed crop-year format. | Correct only when supported by source information. |
| CURCUMIN | Must be numeric when provided. The CURCUMIN column takes priority over remarks. | Flag invalid values and review the source record. |

## 5. Business Rule Validation

The following confirmed client rules must be applied during validation.

### 5.1 Variety Rules

- Finger and Bulb must be treated as separate varieties.
- Mixed lots must be treated as Bulb.
- Finger and Bulb prices must not be compared using the same benchmark when separate prices are available.
- If public market data does not distinguish Finger and Bulb:
  - Finger benchmark = Erode modal price.
  - Bulb benchmark = 88% of Erode modal price.

### 5.2 Crop-Year Rules

- New crop = 2025-26.
- Old crop = 2024-25.
- Crop-year classification must follow the client's confirmed mapping.
- Old crop records must remain separately identifiable.

### 5.3 Curcumin Rules

- The CURCUMIN column takes priority over remarks.
- Remarks should be used to identify curcumin information only when the CURCUMIN column is blank.
- Any value extracted from remarks must be documented as a correction or derived value.

### 5.4 Quantity and Rate Rules

- Standardise quantities into quintals.
- One quintal = 100 kg.
- One bag = 70 kg unless the source record states otherwise.
- Rate must be numeric and positive.
- The client's rate rule must be checked against the source unit before conversion or comparison.

## 6. Duplicate and Test Row Checks

Every monthly file must be checked for duplicate and test records.

### 6.1 Duplicate Checks

- Identify records that appear more than once.
- Compare relevant transaction fields before classifying a record as a duplicate.
- Do not automatically remove records only because some values are identical.
- Keep a separate record of duplicate rows.
- Record the reason for setting aside each confirmed duplicate.

### 6.2 Test Row Checks

- Identify sample, test or demonstration records.
- Check suspicious records against the source file.
- Do not include confirmed test records in business analysis.
- Maintain a separate list of excluded test rows with reasons.

## 7. Row Reconciliation

Every row received from the client must be accounted for.

Each row must have one of these statuses:

- `used_as_is`
- `used_after_correction`
- `excluded`

For every monthly file, record:

- Total input rows.
- Rows used without correction.
- Rows used after correction.
- Rows excluded.
- Reason for every excluded row.

The following reconciliation must always hold:

Total Input Rows = Used as-is + Used after correction + Excluded

No input row should be silently deleted or ignored.

## 8. Validation Reporting

A validation report must be generated for every monthly file.

The report should include:

- Monthly file name.
- Total input row count.
- Column-level validation results.
- Missing value counts.
- Invalid value counts.
- Duplicate row count.
- Test row count.
- Corrected row count.
- Excluded row count.
- Reasons for corrections and exclusions.
- Final row reconciliation result.

Validation results must be generated every time the pipeline runs.

## 9. Data Privacy

- Farmer and party personal information must not be exposed in logs.
- Mobile numbers must not appear in validation reports.
- Use anonymised identifiers or codes for analysis.
- Do not upload raw client files to GitHub.
- Do not commit personal or confidential client information.
- Keep original client files secure.

## 10. Acceptance Criteria

The validation task will be considered complete when:

1. Every column in the monthly transaction file has at least one documented validation rule.
2. Validation checks run on every file load.
3. A validation result is printed for every column.
4. Duplicate and test rows are identified and listed.
5. Each excluded row has a written reason.
6. Every input row has a valid processing status.
7. Row reconciliation matches the original input count.
8. Personal information is protected in logs and reports.
9. The validation process follows the confirmed client business rules.
