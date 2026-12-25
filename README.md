# HarvestIQ
## Data Foundation and Market Analytics

### Project Overview
HarvestIQ is a data processing project that combines monthly transaction CSV files into a standardized dataset for market analytics.

### Project Tasks
- Load 12 monthly transaction CSV files.
- Standardize transaction quantities into quintals (Qtl).
- Anonymize farmer identifiers.
- Validate quantity standardization and anonymization.
- Generate processing and validation reports.

### Project Structure
```text
HarvestIQ/
├── data/
│   ├── clean/
│   ├── raw/
│   └── restricted/
├── docs/
│   └── design.md
├── src/
│   ├── standardize_data.py
│   ├── validate_quantity.py
│   ├── validate_anonymization.py
│   ├── review_missing_party_codes.py
│   ├── check_party_mapping.py
│   ├── check_remarks.py
│   └── sample_remarks.py
├── .gitignore
└── README.md
```

### Processing Results
- Monthly source files loaded: 12
- Total transaction rows: 2,476
- Quantity validation: 2,476 records passed.
- Anonymization validation: 2,375 passed; 101 records have missing original party codes and remain unresolved.

### How to Run
Run the following commands from the project root:

```bash
python src/standardize_data.py
python src/validate_quantity.py
python src/validate_anonymization.py
```

### Data Protection
- Original raw files are kept unchanged.
- Personal identifiers are excluded from the standardized analytical dataset.
- Restricted files and raw data are excluded from Git tracking.

### Output Files
- `transactions_standardized.csv`
- `loading_summary.csv`
- `standardization_summary.csv`
- `quantity_validation_report.csv`
- `anonymization_validation_report.csv`

### Documentation
See `docs/design.md` for the project design and detailed processing information.