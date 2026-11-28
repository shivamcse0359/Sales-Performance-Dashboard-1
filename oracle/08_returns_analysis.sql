-- MarginScope return and profitability extension. Run after 01 through 04.
CREATE OR REPLACE VIEW vw_return_performance AS
SELECT r.region_name, p.category,
 COUNT(*) orders, SUM(f.sales_amount) total_sales, SUM(NVL(f.profit_amount,0)) total_profit,
 SUM(CASE WHEN f.return_flag='Y' THEN 1 ELSE 0 END) returned_orders,
 SUM(CASE WHEN f.return_flag='Y' THEN f.sales_amount ELSE 0 END) returned_order_sales,
 100*SUM(CASE WHEN f.return_flag='Y' THEN 1 ELSE 0 END)/COUNT(*) return_rate_pct,
 100*SUM(NVL(f.profit_amount,0))/NULLIF(SUM(f.sales_amount),0) profit_margin_pct
FROM fact_sales f JOIN dim_region r ON r.region_key=f.region_key
JOIN dim_product p ON p.product_key=f.product_key
GROUP BY r.region_name,p.category;

SELECT category, SUM(orders) orders, SUM(returned_orders) returned_orders,
 ROUND(100*SUM(returned_orders)/NULLIF(SUM(orders),0),4) return_rate_pct,
 ROUND(100*SUM(total_profit)/NULLIF(SUM(total_sales),0),4) profit_margin_pct,
 DENSE_RANK() OVER(ORDER BY SUM(returned_order_sales) DESC) returned_sales_rank
FROM vw_return_performance GROUP BY category ORDER BY returned_sales_rank;
