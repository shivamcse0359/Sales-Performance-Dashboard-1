from pathlib import Path
import json
import pandas as pd
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
CLEAN=ROOT/"data"/"clean"/"sales_clean.csv"
OUT=ROOT/"reports"/"charts"
def main():
    if not CLEAN.exists(): raise FileNotFoundError("Run python src/02_clean_data.py first")
    df=pd.read_csv(CLEAN,parse_dates=["order_date"]); OUT.mkdir(parents=True,exist_ok=True)
    monthly=df.groupby(df.order_date.dt.to_period("M")).sales_amount.sum(); monthly.index=monthly.index.astype(str)
    regional=df.groupby("region").sales_amount.sum().sort_values(ascending=False)
    product_sales=df.groupby(["product_category","product_name"]).sales_amount.sum().nlargest(10)
    product_sales.index=[f"{category} - {name}" for category,name in product_sales.index]
    top10=product_sales.sort_values()
    for series,title,name,kind in [(monthly,"Monthly Sales Trend","monthly_sales.png","line"),(regional,"Sales by Region","regional_sales.png","bar"),(top10,"Top 10 Products by Sales","top10_products.png","bar")]:
        kwargs={"kind":kind,"figsize":(11,5)}
        if kind=="line": kwargs["marker"]="o"
        ax=series.plot(**kwargs)
        ax.set_title(title); ax.set_ylabel("Sales amount"); ax.set_xlabel("")
        plt.xticks(rotation=35,ha="right"); plt.tight_layout(); plt.savefig(OUT/name,dpi=160); plt.close()
    result={"total_sales":round(float(df.sales_amount.sum()),2),"total_profit":round(float(df.profit.sum()),2),
      "total_orders":int(df.order_id.nunique()),"units_sold":int(df.quantity.sum()),
      "top_region":str(regional.index[0]),"top_product": " - ".join(map(str, df.groupby(["product_category","product_name"]).sales_amount.sum().idxmax())),
      "best_month":str(monthly.idxmax())}
    (ROOT/"reports"/"insights_summary.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps(result,indent=2))
if __name__=="__main__": main()
