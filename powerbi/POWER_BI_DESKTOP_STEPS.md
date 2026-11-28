# Power BI Desktop: click-by-click build steps

## A. Import data
1. Run the Python pipeline first so data/clean/sales_clean.csv exists.
2. Open Power BI Desktop → Get data → Text/CSV → select data/clean/sales_clean.csv → Transform Data.
3. In Power Query set order_date to Date; quantity, unit_price, discount_pct, sales_amount, profit, shipping_cost to Decimal Number; date_key to Whole Number; return_flag to Text.
4. Select Close & Apply. Rename the imported query to exactly Fact Sales.
5. Optional: View → Themes → Browse for themes → select powerbi/Sales_Dashboard_Theme.json.

## B. Create dimensions
In Modeling → New table, create each table from powerbi/Dimension_Tables.dax separately: Dim Date, Dim Product, Dim Region, Dim Customer.
For Dim Date use its Date column as the date table: Table tools → Mark as date table → Date.

## C. Create relationships (Model view)
Create active, single-direction, one-to-many relationships:
- Dim Date[date_key] → Fact Sales[date_key]
- Dim Product[product_id] → Fact Sales[product_id]
- Dim Region[region_name] → Fact Sales[region]
- Dim Customer[customer_id] → Fact Sales[customer_id]

If Power BI reports a duplicate key, stop and inspect the dimension table; do not change relationship cardinality to many-to-many to hide the issue.

## D. Add measures
Open powerbi/DAX_Measures.dax, create each measure with Modeling → New measure. Profit must reference Fact Sales[profit].

## E. Build one report page
- Top row: 5 Card visuals — Total Sales, Total Profit, Total Orders, Units Sold, Profit Margin %.
- Center-left: Line chart — X-axis Dim Date[full_date] (or Year/Month hierarchy), Y-axis Total Sales.
- Center-right: Clustered bar chart — Y-axis Dim Region[region_name], X-axis Total Sales.
- Bottom-left: Bar chart — Dim Product[product_label] vs Total Sales. Visual filter → Top N → Top 10 by Total Sales → Apply filter.
- Bottom-right: Donut or bar chart — category vs Total Sales.
- Slicers: Dim Date[year_num], Dim Region[region_name], Dim Product[category].
- Optional drill-down: date Year → Quarter → Month; product Category → Product Name.

## F. Validate and save
1. Compare Total Sales card with reports/csv_validation.json.
2. Compare monthly chart values with reports/monthly_sales.csv.
3. Compare Top 10 values with reports/top10_products.csv.
4. Save as powerbi/MarginScope.pbix.
5. Record actual PBIX total sales and row count in docs/DATA_RECONCILIATION_TEMPLATE.md.

The repository provides the data model, DAX, theme and build instructions. The .pbix must be saved by Power BI Desktop; a text placeholder is not a valid PBIX file.
