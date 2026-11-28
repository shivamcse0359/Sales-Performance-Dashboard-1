# Oracle execution order (SQL Developer / SQL*Plus)

Prerequisites: Oracle Database access and SQL*Loader (sqlldr) installed. Run commands from the repository root.

1. Execute oracle/01_schema.sql once to create the five star-schema tables.
2. Execute oracle/02_create_staging_table.sql once to create STG_SALES.
3. Generate the cleaned file first: python src/02_clean_data.py.
4. Load the CSV into staging from a terminal:
   sqlldr USERNAME/PASSWORD@HOST:PORT/SERVICE control=oracle/sales_staging.ctl log=reports/oracle_load.log bad=reports/oracle_rejected_rows.bad
   Replace the connection placeholder with your Oracle connection. Do not commit credentials.
5. Execute oracle/03_staging_and_load.sql to populate dimensions and fact table.
6. Execute oracle/04_views_and_analysis.sql to create KPI/monthly views and run analytical queries.
7. Run `oracle/05_validation.sql` and `oracle/06_export_checks.sql` in SQL*Plus. The latter saves comparison CSVs. After staging has been loaded, `@oracle/07_run_after_staging.sql` runs steps 5–7 together.
8. From the project root, run `python src/07_reconcile.py`. See `reports/reconciliation.json`.

Notes:
- sales_staging.ctl uses the cleaned CSV column order and skips its header.
- For a full reload, use a fresh schema or clear staging/fact/dimension tables in dependency order.
- Native Oracle checks for the MarginScope extension are pending. The expected Python reference is 4,066 rows and 231,163,547.02 sales. Execute 08_returns_analysis.sql after the base pipeline.
