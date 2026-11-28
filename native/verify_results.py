"""Compare actual Oracle/Power BI exports against the cleaned CSV."""
import argparse
import json
from pathlib import Path
from decimal import Decimal
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
REPORTS=ROOT/'reports'

def read(name):
    frame=pd.read_csv(REPORTS/name)
    frame.columns=[str(c).strip('[]') for c in frame.columns]
    return frame

def near(left,right):
    return abs(Decimal(str(left))-Decimal(str(right))) <= Decimal('0.01')

def main(system):
    data=pd.read_csv(ROOT/'data/clean/sales_clean.csv')
    checks={}
    if system=='oracle':
        totals=read('oracle_totals.csv').iloc[0]
        checks['row_count']=int(totals.row_count)==len(data)
        checks['total_sales']=near(totals.total_sales,data.sales_amount.sum())
        monthly=read('oracle_monthly.csv').set_index('month')
        expected_months=data.groupby(data.order_date.str[:7]).sales_amount.sum()
        checks['monthly_keys']=set(monthly.index)==set(expected_months.index)
        checks['monthly_values']=all(near(monthly.loc[k,'total_sales'],v) for k,v in expected_months.items())
        for key,file in [('region','oracle_return_regions.csv'),('product_category','oracle_return_categories.csv')]:
            actual=read(file).set_index(key)
            expected=data.assign(returned=data.return_flag.eq('Y').astype(int),returned_order_sales=data.sales_amount.where(data.return_flag.eq('Y'),0)).groupby(key).agg(orders=('order_id','nunique'),returned_orders=('returned','sum'),returned_order_sales=('returned_order_sales','sum'))
            checks[file+'_keys']=set(actual.index)==set(expected.index)
            checks[file+'_values']=all(near(actual.loc[k,c],expected.loc[k,c]) for k in expected.index for c in expected.columns)
    else:
        from pbixray import PBIXRay
        native=PBIXRay(str(ROOT/'powerbi/MarginScope.pbix'))
        facts=native.get_table('Fact Sales')
        checks['saved_pbix_rows']=len(facts)==len(data)
        checks['saved_pbix_sales']=near(facts.sales_amount.sum(),data.sales_amount.sum())
        checks['saved_pbix_returns']=int(facts.return_flag.eq('Y').sum())==590
        for name,filtered in [('powerbi_all',data),('powerbi_south',data[data.region.eq('South')]),('powerbi_combined',data[data.region.eq('South') & data.product_category.eq('Electronics') & data.order_date.str.startswith('2024')]),('powerbi_returned',data[data.return_flag.eq('Y')])]:
            row=read(name+'.csv').iloc[0]
            expected={'orders':len(filtered),'sales':filtered.sales_amount.sum(),'profit':filtered.profit.sum(),'returns':int(filtered.return_flag.eq('Y').sum()),'return_rate':filtered.return_flag.eq('Y').mean(),'margin':filtered.profit.sum()/filtered.sales_amount.sum()}
            checks[name]=all(abs(float(row[key])-float(val)) <= (1e-9 if key in ('return_rate','margin') else 0.01) for key,val in expected.items())
    result={'system':system,'status':'PASS' if all(checks.values()) else 'FAIL','checks':checks}
    (REPORTS/f'native_{system}_verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
    assert all(checks.values()),result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('system',choices=['oracle','powerbi']);main(p.parse_args().system)
