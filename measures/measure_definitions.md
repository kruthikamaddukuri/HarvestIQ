# HarvestIQ – Business Measure Definitions

## 1\. Average Purchase Price

* Measure: Average purchase price per quintal.
* Grouping: Month, turmeric variety and grade.
* Formula: Total purchase value / Total purchase quantity in quintals.
* Benchmark: Erode modal market price.
* Finger benchmark: Erode modal price.
* Bulb benchmark: Separate Bulb modal price, if available; otherwise 88% of Erode modal price.

## 2\. Average Sale Price

* Measure: Average sale price per quintal.
* Grouping: Buyer and turmeric type.
* Formula: Total sale value / Total sale quantity in quintals.

## 3\. Buyer Payment Delay

* Measure: Days between sale date and payment date.
* Formula: Payment date - Sale date.
* Grouping: Buyer.
* Missing or unreliable payment dates will not be inferred. Such records will be reported separately.

## 4\. Month-End Stock

* Measure: Closing stock in quintals.
* Grouping: Month, turmeric type and grade.
* Formula: Opening stock + Purchases - Sales.
* Finger polished, Finger unpolished, Bulb polished and Bulb unpolished will be reported separately.
* Old-crop stock will be shown separately.

## 5\. Holding Gain

* Measure: Gain from holding turmeric until sale.
* Formula: Sale Value - Purchase-Month Market Benchmark Value - Applicable Holding Costs.
* Allocation: FIFO within each turmeric type.
* Holding cost: Rs. 90 per quintal per month.
* Polishing cost: Rs. 150 per quintal, applied once where applicable.
* Finger benchmark: Erode modal price.
* Bulb benchmark: Separate Bulb price where available; otherwise 88% of Erode modal price.
* Old-crop stock will be reported separately.

## Implementation Notes

* All quantities must be in quintals.
* All rates must be in rupees per quintal.
* Missing market prices and payment dates must not be silently estimated.
* Unconfirmed business rules and calculation edge cases must be documented before final results.

## Client Confirmations and Pending Inputs

### Confirmed Business Rules

- FIFO (First In, First Out) is accepted for holding gain allocation within each confirmed turmeric type.
- Each lot's holding gain must be traceable and documented.
- Holding cost is Rs. 90 per quintal per month.
- Finger benchmark: Erode modal price.
- Bulb benchmark: 88% of Erode Finger modal price, unless public data publishes a separate Bulb price.
- Mixed Finger-Bulb lots are classified as Bulb.
- New crop year is 2025-26.
- Grade mapping: P, Pol and Polished are Polished; UP, Unpol and Unpolished are Unpolished.

### Pending Business Inputs

- Raw remains a separate category until Muthu R. confirms its classification.
- Desp remains excluded from purchase price, sale price and holding gain until Muthu R. confirms its meaning.
- Verified opening stock is pending from the godown count.
- Actual month-end stock figures must remain on hold until verified opening stock is received.
- Final grade mapping cross-check with Muthu R. is pending.

### Calculation Restrictions

- Do not assume or insert an opening stock figure.
- Do not report cumulative purchase-minus-sale movement as actual closing stock.
- Do not finalize holding gain until required transaction classifications and inputs are available.
- Document the FIFO lot allocation and each lot's gain calculation so partners can trace the results.
