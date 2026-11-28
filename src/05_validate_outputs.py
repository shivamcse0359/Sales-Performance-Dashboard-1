"""Validate cleaned CSV outputs and create comparison tables for Oracle/Power BI."""
from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean" / "sales_clean.csv"
REPORT = ROOT / "reports" / "data_quality_report.json"
OUT = ROOT / "reports"
RAW = ROOT / "data/raw/retail_sales_dataset.csv"

def main():
    if not CLEAN.exists() or not REPORT.exists():
        raise FileNotFoundError("Run src/02_clean_data.py before this validation step.")
    df = pd.read_csv(CLEAN, parse_dates=["order_date"])
    raw = pd.read_csv(RAW, usecols=["order_id", "sales_amount"])
    raw["order_id"] = raw["order_id"].astype("string").str.strip()
    source = raw.drop_duplicates("order_id").set_index("order_id").reindex(df.order_id)
    source_sales = pd.to_numeric(source["sales_amount"], errors="coerce")
    source_total = round(float(source_sales.sum()), 2)
    clean_total = round(float(df.sales_amount.sum()), 2)
    quality = json.loads(REPORT.read_text(encoding="utf-8"))
    OUT.mkdir(exist_ok=True)
    monthly = (df.assign(month=df.order_date.dt.to_period("M").astype(str))
                 .groupby("month", as_index=False).agg(total_sales=("sales_amount", "sum"),
                                                       total_profit=("profit", "sum"),
                                                       orders=("order_id", "nunique")))
    regional = (df.groupby("region", as_index=False)
                  .agg(total_sales=("sales_amount", "sum"), total_profit=("profit", "sum"),
                       orders=("order_id", "nunique"))
                  .sort_values("total_sales", ascending=False))
    products = (df.groupby(["product_category", "product_name"], as_index=False)
                  .agg(total_sales=("sales_amount", "sum"), units_sold=("quantity", "sum"))
                  .sort_values(["total_sales", "product_category", "product_name"], ascending=[False, True, True]).head(10))
    monthly.to_csv(OUT / "monthly_sales.csv", index=False)
    regional.to_csv(OUT / "regional_sales.csv", index=False)
    products.to_csv(OUT / "top10_products.csv", index=False)

    checks = {
        "accepted_orders_match_source_sales": bool(source_sales.notna().all() and
            df.sales_amount.reset_index(drop=True).eq(source_sales.reset_index(drop=True)).all()),
        "source_sales_matches_clean_total": clean_total == source_total,
        "row_count_matches_quality_report": len(df) == quality.get("clean_rows"),
        "sales_matches_quality_report": round(float(df.sales_amount.sum()), 2) == quality.get("total_sales"),
        "profit_matches_quality_report": round(float(df.profit.sum()), 2) == quality.get("total_profit"),
        "order_ids_unique": bool(df.order_id.is_unique),
        "positive_sales": bool((df.sales_amount > 0).all()),
        "positive_quantity": bool((df.quantity > 0).all()),
        "valid_dates": bool(df.order_date.notna().all()),
        "required_dimensions_present": bool(df[["region", "product_category", "product_name"]].notna().all().all()),
    }
    result = {
        "status": "PASS" if all(checks.values()) else "FAIL",
        "row_count": int(len(df)),
        "distinct_orders": int(df.order_id.nunique()),
        "total_sales": clean_total,
        "accepted_source_sales": source_total,
        "raw_row_count": int(len(raw)),
        "total_profit": round(float(df.profit.sum()), 2),
        "units_sold": int(df.quantity.sum()),
        "checks": checks,
        "note": "CSV-only checks. Oracle and Power BI reconciliation must be completed after those systems are run."
    }
    (OUT / "csv_validation.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    if result["status"] != "PASS":
        raise SystemExit(1)

if __name__ == "__main__":
    main()
