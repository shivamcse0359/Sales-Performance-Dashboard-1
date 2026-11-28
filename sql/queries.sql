-- 1. Overall KPIs
SELECT COUNT(DISTINCT order_id) AS total_orders, ROUND(SUM(revenue), 2) AS total_revenue, ROUND(SUM(profit), 2) AS total_profit, ROUND(SUM(revenue) / COUNT(DISTINCT order_id), 2) AS average_order_value FROM fact_sales;

-- 2. Monthly revenue
SELECT strftime('%Y-%m', order_date) AS month, ROUND(SUM(revenue), 2) AS revenue FROM fact_sales GROUP BY month ORDER BY month;

-- 3. Revenue by region
SELECT r.region_name, ROUND(SUM(f.revenue), 2) AS revenue FROM fact_sales f JOIN dim_region r USING(region_id) GROUP BY r.region_name ORDER BY revenue DESC;

-- 4. Revenue and profit by category
SELECT c.category_name, ROUND(SUM(f.revenue), 2) AS revenue, ROUND(SUM(f.profit), 2) AS profit FROM fact_sales f JOIN dim_category c USING(category_id) GROUP BY c.category_name ORDER BY revenue DESC;
