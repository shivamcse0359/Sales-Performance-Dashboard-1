OPTIONS (SKIP=1)
LOAD DATA
INFILE 'data/clean/sales_clean.csv'
INTO TABLE stg_sales
APPEND
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
 order_id CHAR(50), order_date_txt CHAR(30), customer_id CHAR(50),
 customer_name CHAR(200), age DECIMAL EXTERNAL, gender CHAR(30), region CHAR(100),
 city CHAR(100), product_category CHAR(100), product_name CHAR(200),
 quantity DECIMAL EXTERNAL, unit_price DECIMAL EXTERNAL, discount_pct DECIMAL EXTERNAL,
 sales_amount DECIMAL EXTERNAL, profit DECIMAL EXTERNAL, shipping_cost DECIMAL EXTERNAL,
 payment_method CHAR(50), customer_satisfaction DECIMAL EXTERNAL, return_flag CHAR(1),
 order_status CHAR(30), days_to_ship DECIMAL EXTERNAL, product_id CHAR(300),
 date_key INTEGER EXTERNAL, year_num INTEGER EXTERNAL, month_num INTEGER EXTERNAL,
 month_name CHAR(15), profit_margin DECIMAL EXTERNAL
)
