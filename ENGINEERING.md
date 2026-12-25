![Dashboard](Output.png)
# RetailSync — Legacy ETL Migration Pipeline

End-to-end simulation of migrating a legacy **Informatica/SSIS** flat-file ETL to a modern **PySpark + Apache Airflow** pipeline, processing **SAP/D365-style ERP data**.

## What This Project Demonstrates

| Legacy (Before) | Modern (After) |
|---|---|
| Informatica flat-file extraction | PySpark schema-enforced ingestion |
| SSIS Lookup Transformation | PySpark broadcast joins |
| Informatica Expression Transform | PySpark withColumn / UDFs |
| SSIS Conditional Split | PySpark filter + when/otherwise |
| Informatica Aggregator | PySpark groupBy + window functions |
| SSIS flat file destination | Parquet columnar output |
| Informatica Workflow Manager | Apache Airflow DAG |
| Manual data quality checks | Automated Z-score + referential integrity |

## Architecture

```
SAP Sales Orders (CSV)  ─┐
D365 Inventory (CSV)    ─┼─► Legacy Extractor ──► SQLite Staging
ERP Customers (CSV)     ─┘   (SSIS simulation)

                              ▼

                         Data Quality Checks
                         (null rates, dupes, outliers, Z-score)

                              ▼

                         PySpark Pipeline
                         (schema enforcement, joins, RFM, ranking)

                              ▼

                    Parquet Output + Comparison Report
```

## Quick Start

```bash
# 1. Install dependencies
pip install pandas numpy pyarrow sqlalchemy

# 2. Run the full pipeline
python run_all.py

# 3. View outputs
ls data/output/
```

## Files

| File | What It Does |
|---|---|
| `generate_sample_data.py` | Generates 10K SAP-style records with injected quality issues |
| `legacy_extractor.py` | Simulates Informatica/SSIS flat-file ETL (the BEFORE state) |
| `data_quality.py` | Automated checks — nulls, dupes, outliers, referential integrity |
| `modern_pipeline.py` | PySpark migration (falls back to pandas if Spark not installed) |
| `pipeline_comparison.py` | Validates legacy vs modern output parity |
| `run_all.py` | Runs all steps sequentially — no Airflow needed for local demo |
| `dags/retailsync_dag.py` | Apache Airflow DAG for production orchestration |

## Data Quality Checks Implemented

- Null rate per column
- Duplicate primary key detection
- Z-score outlier detection on amount field
- Blank/empty referential ID detection
- Date range validation (nulls + future dates)
- Negative value detection

## Resume Bullet

**RetailSync — Legacy ETL Migration Pipeline** · Python · PySpark · Apache Airflow · Parquet

Simulated end-to-end migration from legacy Informatica/SSIS flat-file ETL to a modern PySpark pipeline processing 10,000 SAP/D365-style ERP records. Implemented automated data quality layer (Z-score outlier detection, referential integrity, null rate profiling), RFM customer segmentation, and Apache Airflow DAG orchestration replacing manual Informatica Workflow Manager scheduling. Output written to Parquet replicating Azure Data Factory sink patterns.
