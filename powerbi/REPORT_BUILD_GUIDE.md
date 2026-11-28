# Power BI report build guide

Import `data/clean/sales_clean.csv` into Power BI Desktop as **Fact Sales**. Alternatively, connect to the Oracle star schema.

## Model relationships
- Dim Date[date_key] 1 → * Fact Sales[date_key]
- Dim Product[product_id] 1 → * Fact Sales[product_id]
- Dim Region[region_name] 1 → * Fact Sales[region]
- Dim Customer[customer_id] 1 → * Fact Sales[customer_id]
Use the calculated table definitions in [Dimension_Tables.dax](Dimension_Tables.dax), then create the listed one-to-many, single-direction relationships from dimensions to Fact Sales. Mark Dim Date[Date] as the date table.

## Required report page
1. Five KPI cards: Total Sales, Total Profit, Total Orders, Units Sold, Profit Margin %.
2. Monthly Sales line chart (Year → Month hierarchy).
3. Regional Sales bar chart.
4. Top 10 Products bar chart using Dim Product[product_label] (Top N = 10 by Total Sales).
5. Sales by Product Category visual.
6. At least three slicers: Year/Month, Region, Product Category.
7. Drill-down: Year → Quarter → Month and Category → Product Name.

Optional: Return Rate % card, payment method and order status slicers, region drill-through page.

## Reconciliation
Compare cleaned CSV `sales_amount` sum, Oracle `SUM(fact_sales.sales_amount)`, and Power BI [Total Sales]. Variance % = ABS(tool total - CSV total) / CSV total × 100. Required maximum variance: 0.1%. Compare row counts, Top 10 products and monthly totals too.

Save the completed report from Power BI Desktop as `powerbi/MarginScope.pbix`.

**This guide and DAX file are not a PBIX.** A genuine PBIX must be saved from Power BI Desktop after creating the model and visuals.
