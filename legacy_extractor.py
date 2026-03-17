"""
legacy_extractor.py
Simulates Informatica/SSIS flat-file ETL extraction and transformation.
This is the BEFORE state — the legacy pipeline being replaced.
"""
import pandas as pd
import sqlite3
import os

os.makedirs('data/staging', exist_ok=True)

def extract_legacy_erp():
    """Simulates SSIS flat-file source adapter reading SAP/D365 exports."""
    orders    = pd.read_csv('data/raw/sap_sales_orders.csv')
    inventory = pd.read_csv('data/raw/d365_inventory.csv')
    customers = pd.read_csv('data/raw/erp_customers.csv')
    print(f"[LEGACY EXTRACT] Orders: {len(orders)} | Inventory: {len(inventory)} | Customers: {len(customers)}")
    return orders, inventory, customers

def transform_legacy(orders, inventory, customers):
    """Simulates Informatica mapping transformations — row-by-row, no schema enforcement."""
    orders['order_date']  = pd.to_datetime(orders['order_date'], errors='coerce')
    orders['amount']      = pd.to_numeric(orders['amount'], errors='coerce').fillna(0)
    orders['customer_id'] = orders['customer_id'].astype(str).str.strip().str.upper()

    # Simulate SSIS Lookup Transformation
    merged = orders.merge(customers, on='customer_id', how='left')
    merged = merged.merge(inventory[['product_id','category','unit_cost']], on='product_id', how='left')

    # Simulate Informatica Expression transformation
    merged['profit_margin'] = ((merged['amount'] - merged['unit_cost']) / merged['amount'].replace(0,1) * 100).round(2)
    merged['order_year']    = merged['order_date'].dt.year
    merged['order_month']   = merged['order_date'].dt.month

    print(f"[LEGACY TRANSFORM] Output rows: {len(merged)}")
    return merged

def load_to_staging(df):
    """Simulates SSIS Destination Adapter — loads to SQLite staging (like SQL Server staging DB)."""
    conn = sqlite3.connect('data/staging/legacy_staging.db')
    df.to_sql('staging_orders', conn, if_exists='replace', index=False)
    conn.close()
    print(f"[LEGACY LOAD] {len(df)} rows loaded to staging DB")

def run_legacy_pipeline():
    orders, inventory, customers = extract_legacy_erp()
    transformed = transform_legacy(orders, inventory, customers)
    load_to_staging(transformed)
    return transformed

if __name__ == '__main__':
    run_legacy_pipeline()
