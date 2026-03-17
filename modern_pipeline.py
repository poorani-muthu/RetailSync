"""
modern_pipeline.py
PySpark migration of legacy Informatica/SSIS ETL.
Falls back to pandas if PySpark not installed.
Saves to CSV instead of Parquet for zero-dependency local demo.
"""
import os, pandas as pd, numpy as np
os.makedirs('data/output', exist_ok=True)

try:
    from pyspark.sql import SparkSession
    from pyspark.sql.functions import *
    from pyspark.sql.window import Window
    SPARK_AVAILABLE = True
except ImportError:
    SPARK_AVAILABLE = False

def run_pandas_pipeline():
    orders    = pd.read_csv('data/raw/sap_sales_orders.csv')
    customers = pd.read_csv('data/raw/erp_customers.csv')
    inventory = pd.read_csv('data/raw/d365_inventory.csv')

    # Clean — schema enforcement (replaces SSIS data type transformations)
    orders['customer_id'] = orders['customer_id'].astype(str).str.strip().str.upper()
    orders['amount']      = pd.to_numeric(orders['amount'], errors='coerce').fillna(0)
    orders['order_date']  = pd.to_datetime(orders['order_date'], errors='coerce')

    # Filter and deduplicate (replaces SSIS Conditional Split + Sort + Remove Duplicates)
    orders = orders.dropna(subset=['order_date'])
    orders = orders[orders['customer_id'].str.len() > 0]
    orders = orders.drop_duplicates(subset=['order_id'])

    # Enrich — replaces SSIS Lookup Transformation
    enriched = orders \
        .merge(customers[['customer_id','customer_name','city','segment']],
               on='customer_id', how='left') \
        .merge(inventory[['product_id','category','unit_cost']],
               on='product_id', how='left')

    # Derived columns — replaces Informatica Expression Transformation
    enriched['profit_margin'] = (
        (enriched['amount'] - enriched['unit_cost'].fillna(0)) /
        enriched['amount'].replace(0, np.nan) * 100
    ).round(2)
    enriched['order_month'] = enriched['order_date'].dt.to_period('M').astype(str)

    # Window function — rank within region (replaces Informatica Rank Transformation)
    enriched['rank_in_region'] = enriched.groupby('region')['amount'] \
        .rank(method='dense', ascending=False).astype(int)

    # RFM scoring — replaces Informatica Aggregator Transformation
    rfm = enriched.groupby('customer_id').agg(
        frequency  = ('order_id',   'count'),
        monetary   = ('amount',     'sum'),
        last_order = ('order_date', 'max')
    ).reset_index()
    rfm['recency_days'] = (pd.Timestamp.now() - rfm['last_order']).dt.days
    rfm['rfm_segment'] = pd.cut(
        rfm['monetary'],
        bins=[0, 10000, 50000, 100000, float('inf')],
        labels=['At Risk', 'Potential', 'Loyal', 'Champions']
    )

    # Monthly revenue summary
    monthly = enriched.groupby('order_month').agg(
        total_revenue = ('amount',   'sum'),
        order_count   = ('order_id', 'count')
    ).reset_index()

    # Save outputs (CSV — no pyarrow needed)
    enriched.to_csv('data/output/enriched_orders.csv', index=False)
    rfm.to_csv('data/output/rfm_scores.csv', index=False)
    monthly.to_csv('data/output/monthly_summary.csv', index=False)

    print(f"[MODERN PIPELINE] Complete:")
    print(f"  Enriched orders : {len(enriched):,} rows")
    print(f"  RFM profiles    : {len(rfm):,} customers")
    print(f"  Monthly summary : {len(monthly)} months")
    print(f"  RFM segments    : {rfm['rfm_segment'].value_counts().to_dict()}")
    return enriched, rfm

def run_spark_pipeline():
    spark = SparkSession.builder.appName("RetailSync").getOrCreate()
    spark.sparkContext.setLogLevel("ERROR")
    orders_df    = spark.read.csv('data/raw/sap_sales_orders.csv', header=True, inferSchema=True)
    customers_df = spark.read.csv('data/raw/erp_customers.csv',    header=True)
    inventory_df = spark.read.csv('data/raw/d365_inventory.csv',   header=True)
    cleaned = orders_df \
        .withColumn('customer_id', upper(trim(col('customer_id')))) \
        .withColumn('amount', coalesce(col('amount').cast('double'), lit(0.0))) \
        .withColumn('order_date', to_date(col('order_date'))) \
        .filter(col('order_date').isNotNull()) \
        .dropDuplicates(['order_id'])
    enriched = cleaned \
        .join(customers_df.select('customer_id','customer_name','city','segment'), 'customer_id', 'left') \
        .join(inventory_df.select('product_id','category','unit_cost'), 'product_id', 'left')
    w = Window.partitionBy('region').orderBy(desc('amount'))
    enriched = enriched.withColumn('rank_in_region', rank().over(w))
    enriched.write.mode('overwrite').csv('data/output/enriched_orders_spark', header=True)
    print(f"[SPARK PIPELINE] Complete: {enriched.count()} rows")
    spark.stop()

if __name__ == '__main__':
    if SPARK_AVAILABLE:
        run_spark_pipeline()
    else:
        run_pandas_pipeline()
