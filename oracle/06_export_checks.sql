-- SQL*Plus 12.2+ or SQLcl. Run from the project root after 03–05.
WHENEVER SQLERROR EXIT SQL.SQLCODE
SET FEEDBACK OFF
SET TERMOUT OFF
SET NUMWIDTH 30
SET MARKUP CSV ON QUOTE ON
ALTER SESSION SET NLS_NUMERIC_CHARACTERS = '.,';

SPOOL reports/oracle_totals.csv
SELECT COUNT(*) AS "row_count", SUM(sales_amount) AS "total_sales" FROM fact_sales;
SPOOL OFF

SPOOL reports/oracle_monthly.csv
SELECT TO_CHAR(year_num, 'FM0000') || '-' || TO_CHAR(month_num, 'FM00') AS "month",
       monthly_sales AS "total_sales"
FROM vw_monthly_sales ORDER BY year_num, month_num;
SPOOL OFF

SPOOL reports/oracle_top10.csv
SELECT category AS "product_category", product_name AS "product_name", total_sales AS "total_sales"
FROM (
 SELECT p.category, p.product_name, SUM(f.sales_amount) AS total_sales,
        ROW_NUMBER() OVER (ORDER BY SUM(f.sales_amount) DESC, p.category, p.product_name) AS rn
 FROM fact_sales f JOIN dim_product p ON p.product_key=f.product_key
 GROUP BY p.category, p.product_name
) WHERE rn <= 10 ORDER BY rn;
SPOOL OFF
SET TERMOUT ON
