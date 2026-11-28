PRAGMA foreign_keys = ON;
DROP TABLE IF EXISTS fact_sales;
DROP TABLE IF EXISTS dim_region;
DROP TABLE IF EXISTS dim_category;

CREATE TABLE dim_region (region_id INTEGER PRIMARY KEY, region_name TEXT NOT NULL UNIQUE);
CREATE TABLE dim_category (category_id INTEGER PRIMARY KEY, category_name TEXT NOT NULL UNIQUE);
CREATE TABLE fact_sales (
    sales_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id TEXT NOT NULL UNIQUE,
    order_date TEXT NOT NULL,
    product TEXT NOT NULL,
    quantity INTEGER NOT NULL CHECK(quantity > 0),
    unit_price REAL CHECK(unit_price >= 0),
    discount REAL CHECK(discount BETWEEN 0 AND 1),
    revenue REAL NOT NULL,
    profit REAL,
    return_flag TEXT CHECK(return_flag IN ('Y','N')),
    region_id INTEGER NOT NULL,
    category_id INTEGER NOT NULL,
    FOREIGN KEY(region_id) REFERENCES dim_region(region_id),
    FOREIGN KEY(category_id) REFERENCES dim_category(category_id)
);
