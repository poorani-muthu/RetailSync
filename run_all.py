"""
run_all.py — Run the complete RetailSync pipeline locally (no Airflow needed)
Usage: python run_all.py
"""
import sys, traceback

steps = [
    ("Generate ERP sample data",    "generate_sample_data",  None),
    ("Run legacy ETL (SSIS sim)",   "legacy_extractor",      "run_legacy_pipeline"),
    ("Run data quality checks",     "data_quality",          "run_data_quality_checks"),
    ("Run modern PySpark pipeline", "modern_pipeline",       "run_pandas_pipeline"),
    ("Compare legacy vs modern",    "pipeline_comparison",   "compare_pipelines"),
]

import pandas as pd
for name, module, func in steps:
    print(f"\n{'='*60}")
    print(f"STEP: {name}")
    print('='*60)
    try:
        mod = __import__(module)
        if func:
            if func == "run_data_quality_checks":
                df = pd.read_csv('data/raw/sap_sales_orders.csv')
                getattr(mod, func)(df)
            else:
                getattr(mod, func)()
        else:
            pass  # generate_sample_data runs on import
    except Exception as e:
        print(f"ERROR in {name}: {e}")
        traceback.print_exc()

print("\n" + "="*60)
print("RetailSync pipeline complete!")
print("Outputs in data/output/")
print("  - enriched_orders.csv")
print("  - rfm_scores.csv")
print("  - dq_report.json")
print("  - comparison_report.json")
