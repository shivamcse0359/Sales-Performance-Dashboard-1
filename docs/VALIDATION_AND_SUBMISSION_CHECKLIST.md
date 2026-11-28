# Validation and submission checklist

## Python
- [ ] Download source CSV to data/raw/retail_sales_dataset.csv.
- [ ] Run python src/01_generate_data.py.
- [ ] Run python src/02_clean_data.py.
- [ ] Inspect reports/data_quality_report.json.
- [ ] Run python src/04_analysis_charts.py.
- [ ] Run python src/05_validate_outputs.py and inspect reports/csv_validation.json.
- [ ] Use reports/monthly_sales.csv, reports/regional_sales.csv and reports/top10_products.csv for cross-tool comparison.
- [ ] Run python -m pytest -q.

## Oracle
- [ ] Follow oracle/00_RUN_ORDER.md in order.
- [ ] Execute oracle/01_schema.sql and oracle/02_create_staging_table.sql.
- [ ] Load data/clean/sales_clean.csv using SQL*Loader and oracle/sales_staging.ctl.
- [ ] Execute oracle/03_staging_and_load.sql, oracle/04_views_and_analysis.sql and oracle/05_validation.sql.
- [ ] Record Oracle row count and total sales.

## Power BI
- [ ] Follow powerbi/POWER_BI_DESKTOP_STEPS.md.
- [ ] Import cleaned CSV or connect to Oracle.
- [ ] Create dimension tables and relationships.
- [ ] Add measures from DAX_Measures.dax and optional theme JSON.
- [ ] Build five KPI cards, monthly trend, regional chart, Top 10 products and category visual.
- [ ] Add at least three slicers and drill-down.
- [ ] Save powerbi/Sales_Performance_Dashboard.pbix.

## Acceptance and submission
- [ ] Compare CSV, Oracle and Power BI row counts.
- [ ] Confirm total sales variance is <=0.1%.
- [ ] Verify monthly trend and Top 10 products across systems.
- [ ] Fill docs/DATA_RECONCILIATION_TEMPLATE.md with actual measured values.
- [ ] Record demo video using docs/DEMO_VIDEO_SCRIPT.md.
- [ ] Do not mark unexecuted Oracle/Power BI checks as passed.
