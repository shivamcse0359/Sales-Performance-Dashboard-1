WHENEVER SQLERROR EXIT SQL.SQLCODE
SET FEEDBACK OFF
SET NUMWIDTH 30
SET MARKUP CSV ON QUOTE ON
ALTER SESSION SET NLS_NUMERIC_CHARACTERS='.,';
SPOOL reports/oracle_return_regions.csv
SELECT region_name AS "region",SUM(orders) AS "orders",SUM(returned_orders) AS "returned_orders",
 SUM(returned_order_sales) AS "returned_order_sales"
FROM vw_return_performance GROUP BY region_name ORDER BY region_name;
SPOOL OFF
SPOOL reports/oracle_return_categories.csv
SELECT category AS "product_category",SUM(orders) AS "orders",SUM(returned_orders) AS "returned_orders",
 SUM(returned_order_sales) AS "returned_order_sales",SUM(total_profit) AS "profit",SUM(total_sales) AS "sales"
FROM vw_return_performance GROUP BY category ORDER BY category;
SPOOL OFF
