"""Cleaning logic for the Kaggle retail-sales source dataset."""
from __future__ import annotations
import pandas as pd

REQUIRED = ["order_id", "order_date", "region", "product_category", "product_name",
            "quantity", "sales_amount", "profit"]

def clean_sales(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    df = raw.copy()
    df.columns = [str(c).strip().lower() for c in df.columns]
    missing = sorted(set(REQUIRED) - set(df.columns))
    if missing:
        raise ValueError(f"Source CSV is missing required columns: {missing}")

    report = {"source_rows": int(len(df)), "source_columns": int(len(df.columns))}
    df = df.dropna(how="all").copy()
    report["fully_empty_rows_removed"] = report["source_rows"] - int(len(df))

    # Parse mixed source date formats without inventing replacement dates.
    source_dates = df["order_date"].astype("string").str.strip()
    parsed_dates = pd.Series(pd.NaT, index=df.index, dtype="datetime64[ns]")
    formats = [
        (r"\d{4}-\d{2}-\d{2}", "%Y-%m-%d"),
        (r"\d{1,2}/\d{1,2}/\d{4}", "%d/%m/%Y"),
        (r"[A-Za-z]+ \d{1,2}, \d{4}", "%B %d, %Y"),
    ]
    for pattern, date_format in formats:
        matched = source_dates.str.fullmatch(pattern, na=False)
        parsed_dates.loc[matched] = pd.to_datetime(
            source_dates.loc[matched], format=date_format, errors="coerce"
        )
    df["order_date"] = parsed_dates
    for col in ["quantity", "unit_price", "discount_pct", "sales_amount", "profit",
                "shipping_cost", "age", "customer_satisfaction", "days_to_ship"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    before = len(df)
    df["order_id"] = df["order_id"].astype("string").str.strip().replace("", pd.NA)
    df = df.dropna(subset=["order_id"]).drop_duplicates(subset=["order_id"], keep="first")
    report["missing_or_duplicate_order_rows_removed"] = before - int(len(df))

    before = len(df)
    df = df.dropna(subset=["order_date", "quantity", "sales_amount"])
    report["missing_core_metric_or_date_rows_removed"] = before - int(len(df))

    # Dataset-specific sentinel handling: 999 quantity is not a plausible order quantity.
    before = len(df)
    df = df[(df["quantity"] > 0) & (df["quantity"] < 999)]
    report["invalid_quantity_rows_removed"] = before - int(len(df))

    before = len(df)
    if "unit_price" not in df.columns:
        df["unit_price"] = pd.NA
    df = df[(df["sales_amount"] > 0) & (df["unit_price"].isna() | (df["unit_price"] > 0))]
    report["invalid_sales_or_price_rows_removed"] = before - int(len(df))

    # Keep negative profit: loss-making orders are valid business observations.
    # Keep satisfaction nulls as null; this project does not calculate satisfaction KPIs.
    text_cols = ["customer_id", "customer_name", "gender", "region", "city",
                 "product_category", "product_name", "payment_method", "order_status"]
    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].fillna("Unknown").astype(str).str.strip()
            df[col] = df[col].replace("", "Unknown")

    if "discount_pct" in df.columns:
        df["discount_pct"] = df["discount_pct"].where(df["discount_pct"].between(0, 1), pd.NA)
    if "return_flag" in df.columns:
        df["return_flag"] = df["return_flag"].astype("string").str.lower().map(
            {"true": True, "false": False, "1": True, "0": False, "y": True, "n": False}
        ).fillna(False).map({True: "Y", False: "N"})

    df["product_id"] = df["product_category"] + "|" + df["product_name"]
    df["date_key"] = df["order_date"].dt.strftime("%Y%m%d").astype(int)
    df["year"] = df["order_date"].dt.year
    df["month_num"] = df["order_date"].dt.month
    df["month_name"] = df["order_date"].dt.strftime("%B")
    df["profit_margin"] = (df["profit"] / df["sales_amount"]).where(df["sales_amount"].ne(0))
    df = df.sort_values(["order_date", "order_id"]).reset_index(drop=True)

    report["clean_rows"] = int(len(df))
    report["rows_removed_total"] = report["source_rows"] - report["clean_rows"]
    report["clean_date_min"] = df["order_date"].min().strftime("%Y-%m-%d") if len(df) else None
    report["clean_date_max"] = df["order_date"].max().strftime("%Y-%m-%d") if len(df) else None
    report["total_sales"] = round(float(df["sales_amount"].sum()), 2)
    report["total_profit"] = round(float(df["profit"].sum()), 2)
    report["total_orders"] = int(df["order_id"].nunique())
    report["units_sold"] = int(df["quantity"].sum())
    report["remaining_nulls"] = {k: int(v) for k, v in df.isna().sum().items() if v}
    return df, report
