"""
data_quality.py — Automated data quality checks (replaces Informatica Data Quality / SSIS validation)
"""
import pandas as pd, numpy as np, json, os
from datetime import datetime
os.makedirs('data/output', exist_ok=True)

def run_data_quality_checks(df, table_name='orders'):
    report = {
        'table': table_name, 'run_timestamp': datetime.now().isoformat(),
        'total_rows': len(df), 'checks': {}, 'passed': True, 'warnings': []
    }
    null_rates = (df.isnull().sum() / len(df) * 100).round(2).to_dict()
    report['checks']['null_rates'] = null_rates
    high_null = {k:v for k,v in null_rates.items() if v > 10}
    if high_null: report['warnings'].append(f'High null columns: {high_null}')

    if 'order_id' in df.columns:
        dupes = int(df.duplicated('order_id').sum())
        report['checks']['duplicate_order_ids'] = dupes
        if dupes > 0: report['warnings'].append(f'{dupes} duplicate order IDs — will be removed in modern pipeline')

    if 'amount' in df.columns:
        amounts = pd.to_numeric(df['amount'], errors='coerce').dropna()
        mean, std = amounts.mean(), amounts.std()
        outliers = int((abs(amounts - mean) > 3 * std).sum())
        report['checks']['amount_outliers_zscore'] = outliers
        report['checks']['amount_mean']  = round(float(mean), 2)
        report['checks']['amount_stdev'] = round(float(std), 2)

    if 'customer_id' in df.columns:
        blank = int((df['customer_id'].astype(str).str.strip() == '').sum())
        report['checks']['blank_customer_ids'] = blank

    if 'order_date' in df.columns:
        dates = pd.to_datetime(df['order_date'], errors='coerce')
        report['checks']['null_order_dates']   = int(dates.isnull().sum())
        report['checks']['future_order_dates'] = int((dates > pd.Timestamp.now()).sum())

    with open('data/output/dq_report.json', 'w') as f:
        json.dump(report, f, indent=2)

    print(f"[DATA QUALITY] {len(df):,} rows checked")
    for k, v in report['checks'].items():
        if k != 'null_rates': print(f"  {k}: {v}")
    if report['warnings']:
        for w in report['warnings']: print(f"  WARNING: {w}")
    return report

if __name__ == '__main__':
    df = pd.read_csv('data/raw/sap_sales_orders.csv')
    run_data_quality_checks(df, 'sap_sales_orders')
