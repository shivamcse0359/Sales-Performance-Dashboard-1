-- Run after oracle/01_schema.sql. Create this table BEFORE SQL*Loader.
CREATE TABLE stg_sales (
 order_id VARCHAR2(50), order_date_txt VARCHAR2(30), customer_id VARCHAR2(50),
 customer_name VARCHAR2(200), age NUMBER(5), gender VARCHAR2(30), region VARCHAR2(100),
 city VARCHAR2(100), product_category VARCHAR2(100), product_name VARCHAR2(200),
 quantity NUMBER(12,2), unit_price NUMBER(14,2), discount_pct NUMBER(8,5),
 sales_amount NUMBER(16,2), profit NUMBER(16,2), shipping_cost NUMBER(14,2),
 payment_method VARCHAR2(50), customer_satisfaction NUMBER(5,2), return_flag CHAR(1),
 order_status VARCHAR2(30), days_to_ship NUMBER(5), product_id VARCHAR2(300),
 date_key NUMBER(8), year_num NUMBER(4), month_num NUMBER(2), month_name VARCHAR2(15),
 profit_margin NUMBER(12,6)
);
