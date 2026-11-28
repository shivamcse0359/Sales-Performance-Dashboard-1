import pandas as pd
from src.cleaning import clean_sales

def sample():
    return pd.DataFrame([
      {"order_id":"A","order_date":"2024-01-01","region":"North","product_category":"Tech","product_name":"PC","quantity":2,"unit_price":10,"discount_pct":.1,"sales_amount":18,"profit":5,"return_flag":False},
      {"order_id":"A","order_date":"2024-01-01","region":"North","product_category":"Tech","product_name":"PC","quantity":2,"unit_price":10,"discount_pct":.1,"sales_amount":18,"profit":5,"return_flag":False},
      {"order_id":"B","order_date":"2024-02-01","region":"West","product_category":"Home","product_name":"Desk","quantity":999,"unit_price":20,"discount_pct":.1,"sales_amount":100,"profit":-5,"return_flag":False},
      {"order_id":"C","order_date":"2024-03-01","region":"East","product_category":"Home","product_name":"Lamp","quantity":1,"unit_price":10,"discount_pct":0,"sales_amount":10,"profit":-2,"return_flag":True}])

def test_deduplicates_and_removes_quantity_sentinel():
    clean, report = clean_sales(sample())
    assert clean.order_id.tolist() == ["A", "C"]
    assert report["source_rows"] == 4 and report["clean_rows"] == 2
    assert report["missing_or_duplicate_order_rows_removed"] == 1
    assert report["invalid_quantity_rows_removed"] == 1

def test_negative_profit_is_preserved():
    clean, _ = clean_sales(sample())
    loss_order = clean.loc[clean.order_id == "C"].iloc[0]
    assert loss_order.profit == -2
    assert loss_order.return_flag == "Y"

def test_required_columns_are_enforced():
    try:
        clean_sales(sample().drop(columns=["product_name"]))
    except ValueError as exc:
        assert "product_name" in str(exc)
    else:
        raise AssertionError("Expected missing column error")
