# Data source and dictionary

## Source
Kaggle Retail Sales Dataset by satyakidas07: [Kaggle dataset page](https://www.kaggle.com/datasets/satyakidas07/retail-sales-dataset). A public mirror used by CI is [Nabamit/Retail_sales_Dataset_kaggle](https://github.com/Nabamit/Retail_sales_Dataset_kaggle). The source CSV is intentionally not committed because its redistribution licence is not confirmed. The mirror describes a synthetic practice dataset with 4,310 rows and 21 columns. It is not confidential HCL/company data. Check the original Kaggle page and licence terms before redistribution: https://www.kaggle.com/datasets/satyakidas07/retail-sales-dataset

## Grain
One row per order. Duplicate order IDs exist; the cleaning pipeline retains the first row per order ID and records the number removed.

## Key fields
order_id, order_date, customer_id, region, city, product_category, product_name, quantity, unit_price, discount_pct, sales_amount, profit, shipping_cost, return_flag, order_status, payment_method, days_to_ship.

## Cleaning decisions
- Drop fully empty rows, missing order IDs and duplicate order IDs (keep first).
- Parse mixed dates with coercion; rows without valid dates are excluded rather than assigned fabricated dates.
- Remove non-positive quantities and source sentinel quantity 999.
- Require positive sales_amount and positive unit_price where present.
- Preserve negative profit as valid loss-making activity.
- Preserve source sales_amount and profit; do not recompute them.
- Leave customer_satisfaction null and exclude it from sales KPIs.
- Report row counts and remaining nulls in reports/data_quality_report.json.
