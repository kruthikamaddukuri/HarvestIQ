# HarvestIQ – Bhavani Turmeric Data Analysis

## 1. Project Overview

HarvestIQ is a data analytics project developed for Bhavani Turmeric Traders.

The project analyses monthly turmeric transaction data using Python to support data-driven business decisions.

## 2. Project Objectives

- Load 12 monthly transaction files.
- Validate row counts.
- Verify file integrity using SHA-256 checksums.
- Identify missing values and duplicate records.
- Validate transaction quantities, rates and amounts.
- Analyse monthly turmeric transactions.
- Create data visualisations.

## 3. Technologies Used

- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn
- GitHub

## 4. Project Structure

```text
Bhavani-Turmeric-Data-Analysis1/
├── data/
│   ├── raw/
│   └── processed/
├── src/
│   ├── data_loading.py
│   ├── data_cleaning.py
│   ├── turmeric_analysis.py
│   └── visualization.py
├── reports/
├── notebooks/
├── visuals/
├── README.md
├── requirements.txt
└── .gitignore
```

## 5. Data Loading and Validation

- Monthly files: 12
- Original rows: 2,476
- Loaded rows: 2,476
- Reconciliation difference: 0
- SHA-256 verification: Passed

## 6. Data Cleaning

- Missing-value assessment
- Duplicate transaction checks
- Quantity and rate validation
- Transaction date validation
- Personal identifier exclusion from cleaned output

## 7. Data Analysis

Monthly analysis includes:
- Total turmeric quantity
- Total transaction amount
- Transaction count
- Weighted average transaction rate

## 8. Visualisations

The project generates:
- Monthly turmeric quantity chart
- Monthly weighted average rate chart
- Monthly transaction amount chart

## 9. How to Run

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the programs:

```bash
python src/data_loading.py
python src/data_cleaning.py
python src/turmeric_analysis.py
python src/visualization.py
```

## 10. Data Privacy

Raw transaction files and transaction-level processed files are excluded from public GitHub uploads.

## 11. Future Work

- Erode market price comparison
- Turmeric stock holding-period analysis
- Storage cost calculations
- Hold versus sell analysis
-