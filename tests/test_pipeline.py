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


def test_explicit_source_date_formats_do_not_swap_iso_month_and_day():
    dates = ["2024-01-02", "2024-02-01", "02/09/2024", "August 17, 2024"]
    rows = []
    for index, date in enumerate(dates):
        row = sample().iloc[0].to_dict()
        row.update(order_id=f"DATE{index}", order_date=date)
        rows.append(row)
    clean, _ = clean_sales(pd.DataFrame(rows))
    actual = clean.set_index("order_id").order_date.dt.strftime("%Y-%m-%d").to_dict()
    assert actual == {"DATE0": "2024-01-02", "DATE1": "2024-02-01",
                      "DATE2": "2024-09-02", "DATE3": "2024-08-17"}
