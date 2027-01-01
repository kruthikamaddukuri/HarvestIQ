# HarvestIQ – Measure Input Column Mapping

## 1. Transaction Type Mapping

| Source TYPE | Standard Category | Status |
|---|---|---|
| PUR | Purchase | Confirmed |
| Purchase | Purchase | Confirmed |
| Kharid | Purchase | Confirmed |
| SALE | Sale | Confirmed |
| Sale | Sale | Confirmed |
| Desp | Separate review category | Pending confirmation |

Desp records must remain separate until the client confirms their meaning.

## 2. Average Purchase Price

Required columns:
- TYPE – Purchase transaction identification.
- TXN_DATE – Purchase date and month.
- VARIETY – Turmeric variety.
- GRADE – Product grade.
- QTY – Purchased quantity.
- UNIT – Original quantity unit.
- RATE – Purchase rate.
- AMOUNT – Purchase transaction value.

## 3. Average Sale Price

Required columns:
- TYPE – Sale transaction identification.
- TXN_DATE – Sale date.
- PARTY_CODE – Buyer identifier.
- VARIETY – Turmeric variety.
- GRADE – Product grade.
- QTY – Sold quantity.
- UNIT – Original quantity unit.
- RATE – Sale rate.
- AMOUNT – Sale transaction value.

## 4. Buyer Payment Delay

Required columns:
- TYPE – Sale transaction identification.
- PARTY_CODE – Buyer identifier.
- TXN_DATE – Sale date.
- PAY_DATE – Payment date.

## 5. Month-End Stock

Required columns:
- TXN_DATE – Transaction date and month.
- TYPE – Purchase or sale movement.
- VARIETY – Turmeric type.
- GRADE – Product grade.
- QTY – Transaction quantity.
- UNIT – Quantity unit.

Additional inputs:
- Verified opening stock.
- Stock adjustments, if any.
- Confirmed polished/unpolished classification.

## 6. Holding Gain

Required columns:
- TXN_DATE – Purchase and sale dates.
- TYPE – Purchase or sale transaction.
- VARIETY – Turmeric type.
- GRADE – Product grade.
- QTY – Quantity.
- UNIT – Quantity unit.
- RATE – Transaction rate.
- AMOUNT – Transaction value.

Additional inputs:
- Erode market benchmark prices.
- FIFO lot allocation.
- Holding and polishing cost rules.
- Verified opening stock and old-crop details.

## Data and Validation Notes

- Convert all quantities into quintals using approved conversion rules.
- Normalize rates to rupees per quintal.
- Do not infer missing payment dates or market prices.
- Do not include Desp in purchase or sale calculations until confirmed.
- Keep buyer identification in outputs using PARTY_CODE only.
- Document unresolved business confirmations.
## 7. Client-Confirmed Variety, Grade and Crop Rules

### 7.1 Grade Mapping (Preliminary Client Confirmation)

| Source GRADE | Standard Classification | Status |
|---|---|---|
| P | Polished | Preliminary confirmation |
| Pol | Polished | Preliminary confirmation |
| Polished | Polished | Preliminary confirmation |
| UP | Unpolished | Preliminary confirmation |
| Unpol | Unpolished | Preliminary confirmation |
| Unpolished | Unpolished | Preliminary confirmation |
| Raw | Separate category | Pending Muthu R. confirmation |

The grade mapping was communicated by Karthikeyan S. Final cross-check with Muthu R. (Godown In-charge) is pending.

### 7.2 Variety and Crop Rules

- Finger and Bulb classification follows the VARIETY field.
- Mixed Finger-Bulb lots are classified as Bulb.
- New crop year is 2025-26.
- Desp remains a separate review category and is excluded from purchase price, sale price and holding gain calculations until confirmed by Muthu R.

### 7.3 Pending Confirmations

- Final classification of Raw.
- Final cross-check of grade mappings with Muthu R.
- Desp transaction meaning and treatment.
