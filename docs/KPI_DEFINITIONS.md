# Problem statement and KPI definitions

## Problem statement
Build a reproducible retail sales analytics workflow that cleans Kaggle transaction data with Python/pandas, loads a dimensional model into Oracle SQL, and presents sales performance in Power BI.

## KPI definitions
| KPI | Definition |
|---|---|
| Total Sales | Sum of source sales_amount |
| Total Profit | Sum of source profit (negative values retained) |
| Total Orders | Distinct count of order_id after deduplication |
| Units Sold | Sum of cleaned quantity |
| Profit Margin % | Total Profit / Total Sales × 100 |
| Average Order Value | Total Sales / Total Orders |
| Monthly Sales | Sum of sales_amount by calendar month |
| Regional Sales | Sum of sales_amount by region |
| Return Rate % | Distinct returned orders / distinct orders × 100 |

## Data-quality rules
- Remove fully empty rows, missing order IDs and duplicate order IDs (keep first).
- Parse mixed date formats; exclude rows with invalid/missing dates from the sales fact.
- Remove non-positive quantities and source sentinel quantity 999.
- Require positive sales_amount; require positive unit_price when present.
- Preserve negative profit as valid loss-making activity.
- Preserve source sales_amount and profit; do not recalculate them.
- Keep customer_satisfaction nulls; it is not part of the sales KPI set.

## Acceptance criteria from the project brief
- Top 10 products and monthly trend must match the cleaned source.
- At least 5 KPI cards and 3 slicers in Power BI.
- CSV, Oracle and Power BI total sales variance <= 0.1%.
- Reconciliation is not complete until Oracle and Power BI have actually been refreshed and compared.
