"""Build return and margin summaries and a portable dashboard for MarginScope."""
from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / 'reports'

def main():
    frame = pd.read_csv(ROOT / 'data/clean/sales_clean.csv', parse_dates=['order_date'])
    frame['returned'] = frame.return_flag.eq('Y').astype(int)
    frame['returned_sales'] = frame.sales_amount.where(frame.return_flag.eq('Y'), 0)
    summary = {
        'orders': int(len(frame)), 'total_sales': round(float(frame.sales_amount.sum()), 2),
        'total_profit': round(float(frame.profit.sum()), 2),
        'returned_orders': int(frame.returned.sum()),
        'return_rate_pct': round(float(frame.returned.mean() * 100), 4),
        'returned_order_sales': round(float(frame.returned_sales.sum()), 2),
        'profit_margin_pct': round(float(frame.profit.sum() / frame.sales_amount.sum() * 100), 4),
    }
    for field in ['region', 'product_category']:
        grouped = frame.groupby(field, as_index=False).agg(
            orders=('order_id', 'nunique'), sales=('sales_amount', 'sum'), profit=('profit', 'sum'),
            returned_orders=('returned', 'sum'), returned_order_sales=('returned_sales', 'sum'))
        grouped['return_rate_pct'] = grouped.returned_orders / grouped.orders * 100
        grouped['profit_margin_pct'] = grouped.profit / grouped.sales * 100
        grouped.round(4).to_csv(REPORTS / f'returns_by_{field}.csv', index=False)
    monthly = frame.assign(month=frame.order_date.dt.strftime('%Y-%m')).groupby('month', as_index=False).agg(
        orders=('order_id', 'nunique'), returned_orders=('returned','sum'), sales=('sales_amount','sum'))
    monthly['return_rate_pct'] = monthly.returned_orders / monthly.orders * 100
    monthly.round(4).to_csv(REPORTS / 'returns_monthly.csv', index=False)
    (REPORTS / 'returns_summary.json').write_text(json.dumps(summary, indent=2)+'\n')
    columns = ['order_id','order_date','region','product_category','product_name','sales_amount','profit','return_flag']
    frame['order_date'] = frame.order_date.dt.strftime('%Y-%m-%d')
    records = frame[columns].to_dict('records')
    template = (ROOT / 'dashboard/template.html').read_text(encoding='utf-8')
    encoded = json.dumps(records, ensure_ascii=False).replace('</', '<\\/')
    (ROOT / 'MarginScope.html').write_text(template.replace('__DATA__', encoded), encoding='utf-8')
    (ROOT / 'dashboard/index.html').write_text(template.replace('__DATA__', encoded), encoding='utf-8')
    print(json.dumps(summary, indent=2))

if __name__ == '__main__':
    main()
