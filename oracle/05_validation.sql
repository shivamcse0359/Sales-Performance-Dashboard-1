-- Compare these metrics with reports/csv_validation.json.
SELECT COUNT(*) AS oracle_fact_rows,
       COUNT(DISTINCT order_id) AS distinct_orders,
       ROUND(SUM(sales_amount),2) AS total_sales,
       ROUND(SUM(NVL(profit_amount,0)),2) AS total_profit,
       SUM(quantity) AS units_sold
FROM fact_sales;

SELECT d.year_num,d.month_num,ROUND(SUM(f.sales_amount),2) monthly_sales
FROM fact_sales f JOIN dim_date d ON d.date_key=f.date_key
GROUP BY d.year_num,d.month_num ORDER BY d.year_num,d.month_num;

SELECT * FROM (
 SELECT p.product_name,p.category,ROUND(SUM(f.sales_amount),2) total_sales,
        ROW_NUMBER() OVER(ORDER BY SUM(f.sales_amount) DESC,p.category,p.product_name) sales_rank
 FROM fact_sales f JOIN dim_product p ON p.product_key=f.product_key
 GROUP BY p.product_name,p.category
) WHERE sales_rank<=10 ORDER BY sales_rank;
