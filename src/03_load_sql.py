from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "data" / "clean" / "sales_clean.csv"
DB = ROOT / "data" / "sales.db"
SCHEMA = ROOT / "sql" / "schema.sql"

def main():
    if not CSV.exists():
        raise FileNotFoundError("Clean data not found. Run: python src/02_clean_data.py")
    df = pd.read_csv(CSV, parse_dates=["order_date"])
    df = df.rename(columns={"product_category": "category", "product_name": "product",
                            "discount_pct": "discount", "sales_amount": "revenue"})
    DB.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB) as con:
        con.executescript(SCHEMA.read_text(encoding="utf-8"))
        regions = pd.DataFrame({"region_name": sorted(df["region"].unique())})
        regions["region_id"] = range(1, len(regions) + 1)
        categories = pd.DataFrame({"category_name": sorted(df["category"].unique())})
        categories["category_id"] = range(1, len(categories) + 1)
        df = df.merge(regions, left_on="region", right_on="region_name")
        df = df.merge(categories, left_on="category", right_on="category_name")
        regions[["region_id", "region_name"]].to_sql("dim_region", con, if_exists="append", index=False)
        categories[["category_id", "category_name"]].to_sql("dim_category", con, if_exists="append", index=False)
        fact = df[["order_id", "order_date", "product", "quantity", "unit_price", "discount", "revenue", "profit", "return_flag", "region_id", "category_id"]].copy()
        fact["order_date"] = fact["order_date"].astype(str)
        fact.to_sql("fact_sales", con, if_exists="append", index=False)
    print(f"SQLite star schema loaded: {DB}")

if __name__ == "__main__":
    main()
