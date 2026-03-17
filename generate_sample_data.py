"""
generate_sample_data.py — Generates SAP/D365-style ERP data with quality issues
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random, os

random.seed(42); np.random.seed(42)
os.makedirs('data/raw', exist_ok=True)
N = 10000

orders = pd.DataFrame({
    'order_id':    [f'SO{i:06d}' for i in range(N)],
    'customer_id': [f'CUST{random.randint(1,500):04d}' for _ in range(N)],
    'product_id':  [f'PROD{random.randint(1,200):04d}' for _ in range(N)],
    'amount':      np.random.lognormal(7,1.5,N).round(2),
    'order_date':  [datetime(2024,1,1)+timedelta(days=random.randint(0,364)) for _ in range(N)],
    'status':      random.choices(['completed','pending','cancelled','returned'],weights=[70,15,10,5],k=N),
    'region':      random.choices(['North','South','East','West'],k=N),
    'salesperson': [f'EMP{random.randint(1,50):03d}' for _ in range(N)],
})
orders.loc[random.sample(range(N),150),'amount'] = None
orders.loc[random.sample(range(N),80),'customer_id'] = ''
orders.loc[random.sample(range(N),40),'order_date'] = None
orders.loc[random.sample(range(N),10),'amount'] = 9999999
orders = pd.concat([orders, orders.sample(50)],ignore_index=True)
orders.to_csv('data/raw/sap_sales_orders.csv',index=False)

inventory = pd.DataFrame({
    'product_id':   [f'PROD{i:04d}' for i in range(1,201)],
    'product_name': [f'Product_{i}' for i in range(1,201)],
    'category':     random.choices(['Electronics','Apparel','Grocery','Home','Sports'],k=200),
    'unit_cost':    np.random.uniform(10,5000,200).round(2),
    'stock_qty':    np.random.randint(0,10000,200),
    'warehouse':    random.choices(['WH-North','WH-South','WH-East','WH-West'],k=200),
    'reorder_point':np.random.randint(50,500,200),
})
inventory.to_csv('data/raw/d365_inventory.csv',index=False)

customers = pd.DataFrame({
    'customer_id':    [f'CUST{i:04d}' for i in range(1,501)],
    'customer_name':  [f'Customer_{i}' for i in range(1,501)],
    'city':           random.choices(['Mumbai','Delhi','Bengaluru','Chennai','Hyderabad','Pune'],k=500),
    'segment':        random.choices(['Enterprise','SMB','Retail','Government'],k=500),
    'credit_limit':   np.random.choice([50000,100000,250000,500000,1000000],500),
    'signup_date':    [datetime(2018,1,1)+timedelta(days=random.randint(0,2190)) for _ in range(500)],
    'account_status': random.choices(['Active','Inactive','Suspended'],weights=[80,15,5],k=500),
})
customers.to_csv('data/raw/erp_customers.csv',index=False)
print("Data generated: sap_sales_orders.csv, d365_inventory.csv, erp_customers.csv")
