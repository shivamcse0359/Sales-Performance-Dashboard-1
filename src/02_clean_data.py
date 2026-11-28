from pathlib import Path
import json
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.cleaning import clean_sales

RAW = ROOT / "data" / "raw" / "retail_sales_dataset.csv"
CLEAN = ROOT / "data" / "clean" / "sales_clean.csv"
REPORT = ROOT / "reports" / "data_quality_report.json"

def main():
    if not RAW.exists():
        raise FileNotFoundError(f"Place Kaggle source CSV at {RAW}")
    clean, report = clean_sales(pd.read_csv(RAW))
    CLEAN.parent.mkdir(parents=True, exist_ok=True)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    clean.to_csv(CLEAN, index=False, date_format="%Y-%m-%d")
    REPORT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
