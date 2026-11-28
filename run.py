"""Rebuild all local MarginScope outputs, then check reconciliation."""
from pathlib import Path
import subprocess
import sys
ROOT = Path(__file__).resolve().parent
for script in ['01_generate_data.py','02_clean_data.py','03_load_sql.py','04_analysis_charts.py','05_validate_outputs.py','06_build_powerbi.py','08_returns_analysis.py','07_reconcile.py']:
    subprocess.run([sys.executable,str(ROOT/'src'/script)],check=True,cwd=ROOT)
