CREATE OR REPLACE VIEW vw_sales_kpis AS
SELECT COUNT(DISTINCT order_id) total_orders,SUM(quantity) units_sold,
 SUM(sales_amount) total_sales,SUM(NVL(profit_amount,0)) total_profit,
 ROUND(100*SUM(NVL(profit_amount,0))/NULLIF(SUM(sales_amount),0),2) profit_margin_pct,
 ROUND(SUM(sales_amount)/NULLIF(COUNT(DISTINCT order_id),0),2) average_order_value
FROM fact_sales;

CREATE OR REPLACE VIEW vw_monthly_sales AS
SELECT d.year_num,d.month_num,d.month_name,SUM(f.sales_amount) monthly_sales,
 SUM(NVL(f.profit_amount,0)) monthly_profit,COUNT(DISTINCT f.order_id) orders
FROM fact_sales f JOIN dim_date d ON d.date_key=f.date_key
GROUP BY d.year_num,d.month_num,d.month_name;

SELECT year_num,month_num,monthly_sales,
 LAG(monthly_sales) OVER(ORDER BY year_num,month_num) previous_month_sales
FROM vw_monthly_sales
ORDER BY year_num,month_num;

SELECT product_name,category,total_sales,sales_rank FROM (
 SELECT p.product_name,p.category,SUM(f.sales_amount) total_sales,
 ROW_NUMBER() OVER(ORDER BY SUM(f.sales_amount) DESC,p.category,p.product_name) sales_rank
 FROM fact_sales f JOIN dim_product p ON p.product_key=f.product_key
 GROUP BY p.product_name,p.category
) WHERE sales_rank<=10 ORDER BY sales_rank;

SELECT r.region_name,SUM(f.sales_amount) total_sales,
 SUM(NVL(f.profit_amount,0)) total_profit,COUNT(DISTINCT f.order_id) orders
FROM fact_sales f JOIN dim_region r ON r.region_key=f.region_key
GROUP BY r.region_name ORDER BY total_sales DESC;

SELECT p.category,SUM(f.sales_amount) total_sales,
 ROUND(100*SUM(f.sales_amount)/NULLIF(SUM(SUM(f.sales_amount)) OVER(),0),2) sales_share_pct
FROM fact_sales f JOIN dim_product p ON p.product_key=f.product_key
GROUP BY p.category ORDER BY total_sales DESC;
