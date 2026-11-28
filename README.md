# MarginScope | Retail Returns and Profitability

Prepared for Shubho Sarkar, roll number 2500320101149.

Repository: https://github.com/shivamcse0359/Sales-Performance-Dashboard-1

MarginScope extends the Sales Performance Dashboard with return-cohort analysis, weighted margins and product-to-order inspection. It provides a distinct analytical focus and report design while retaining the shared cleaning baseline.

## Run on Windows

1. Extract the complete ZIP.
2. Install Python 3.10 or newer. Double-click run_project.bat. It fetches the public source CSV, installs requirements and rebuilds the outputs.
3. Open MarginScope.html in a browser. The included dashboard already contains prepared data and works offline.
4. For Power BI, open powerbi/MarginScope.pbip, select Refresh, inspect both pages and save as MarginScope.pbix. Power BI Desktop is required for the genuine PBIX export.
5. For Oracle, follow oracle/00_RUN_ORDER.md, then execute oracle/08_returns_analysis.sql. Save the Oracle comparison CSVs and run python src/07_reconcile.py.

Manual rebuild after the raw CSV is available uses python run.py. Execute python -m pytest -q for the cleaning tests.

## Added analyses

- Return rate by region, category and month.
- Sales value attached to returned orders, shown separately from recorded source sales.
- Weighted profit margins by category.
- Offline filters for Region, Category, Year and order cohort.
- Top 10 product drill-down to underlying orders.
- A second Power BI report page for returns and margin.

## Definitions

Total sales preserves the source sales_amount. Return rate equals flagged orders divided by accepted orders. Returned-order sales is the sales value of flagged orders. Refund cash flows and net realised revenue cannot be derived from the available return flag alone. Source currency units are retained.

## Data and attribution

The source is the synthetic Kaggle Retail Sales Dataset by satyakidas07, downloaded from the Nabamit/Retail_sales_Dataset_kaggle public mirror. The shared cleaning, Oracle schema and Power BI project builder originate from https://github.com/shubhamabescse27/Sales-Performance-Dashboard. This version adds the analyses, dashboard and documentation described above. AI assistance was used to implement and document the extension. Review the code and findings before presenting.

## Verification

See reports/shubho_validation.json for checks from this version. Python and SQLite are run locally. Native Oracle execution and Power BI Desktop runtime results for this version remain pending. Repository evidence from another version is excluded from its current-run validation.

The original repository URL above records code provenance.
