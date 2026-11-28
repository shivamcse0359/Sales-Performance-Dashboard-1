"""Validate the committed Kaggle source; no synthetic rows are generated."""
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/"data"/"raw"/"retail_sales_dataset.csv"
def main():
    if not RAW.exists(): raise FileNotFoundError(f"Missing source CSV: {RAW}")
    df=pd.read_csv(RAW)
    print(f"Source loaded: {len(df):,} rows x {len(df.columns)} columns")
    print(", ".join(df.columns))
if __name__=="__main__": main()
