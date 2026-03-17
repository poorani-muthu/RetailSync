"""pipeline_comparison.py — Validates legacy vs modern output parity"""
import pandas as pd, sqlite3, json, os
from datetime import datetime
os.makedirs('data/output', exist_ok=True)

def compare_pipelines():
    report = {'timestamp': datetime.now().isoformat(), 'checks': {}}
    conn = sqlite3.connect('data/staging/legacy_staging.db')
    try:
        legacy_df = pd.read_sql('SELECT * FROM staging_orders', conn)
    except: legacy_df = pd.DataFrame()
    conn.close()
    try:
        modern_df = pd.read_csv('data/output/enriched_orders.csv')
    except: modern_df = pd.DataFrame()
    if legacy_df.empty or modern_df.empty:
        print("[COMPARE] Run both pipelines first."); return
    report['checks']['legacy_row_count']  = int(len(legacy_df))
    report['checks']['modern_row_count']  = int(len(modern_df))
    report['checks']['rows_removed_by_dedup'] = int(len(legacy_df) - len(modern_df))
    legacy_rev = float(pd.to_numeric(legacy_df['amount'], errors='coerce').fillna(0).sum())
    modern_rev = float(pd.to_numeric(modern_df['amount'], errors='coerce').fillna(0).sum())
    variance   = float(abs(legacy_rev - modern_rev) / max(legacy_rev, 1) * 100)
    report['checks']['legacy_total_revenue']  = round(legacy_rev, 2)
    report['checks']['modern_total_revenue']  = round(modern_rev, 2)
    report['checks']['revenue_variance_pct']  = round(variance, 4)
    report['checks']['modern_has_rfm']        = str(os.path.exists('data/output/rfm_scores.csv'))
    report['checks']['modern_has_region_rank']= str('rank_in_region' in modern_df.columns)
    with open('data/output/comparison_report.json', 'w') as f:
        json.dump(report, f, indent=2)
    print("[COMPARISON REPORT]")
    for k, v in report['checks'].items(): print(f"  {k}: {v}")

if __name__ == '__main__':
    compare_pipelines()
