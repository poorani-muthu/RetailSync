"""
dags/retailsync_dag.py
Apache Airflow DAG — orchestrates the full RetailSync ETL migration pipeline.
Replaces Informatica Workflow Manager / SSIS SQL Agent scheduling.
"""
from datetime import datetime, timedelta

try:
    from airflow import DAG
    from airflow.operators.python import PythonOperator, BranchPythonOperator
    from airflow.operators.bash import BashOperator
    from airflow.operators.empty import EmptyOperator
    AIRFLOW_AVAILABLE = True
except ImportError:
    AIRFLOW_AVAILABLE = False

import sys
sys.path.insert(0, '/opt/retailsync')

default_args = {
    'owner': 'poorani',
    'depends_on_past': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
    'email_on_failure': True,
    'email_on_retry': False,
}

if AIRFLOW_AVAILABLE:
    with DAG(
        dag_id='retailsync_etl_migration',
        default_args=default_args,
        description='Legacy Informatica/SSIS to PySpark ETL Migration Pipeline',
        schedule_interval='0 6 * * *',  # Daily at 6 AM
        start_date=datetime(2025, 1, 1),
        catchup=False,
        tags=['retail', 'etl', 'migration', 'pyspark'],
        max_active_runs=1,
    ) as dag:

        start = EmptyOperator(task_id='start')

        generate_data = BashOperator(
            task_id='generate_sample_erp_data',
            bash_command='cd /opt/retailsync && python generate_sample_data.py',
        )

        run_legacy = BashOperator(
            task_id='run_legacy_extractor',
            bash_command='cd /opt/retailsync && python legacy_extractor.py',
        )

        run_dq = BashOperator(
            task_id='run_data_quality_checks',
            bash_command='cd /opt/retailsync && python data_quality.py',
        )

        run_modern = BashOperator(
            task_id='run_modern_pyspark_pipeline',
            bash_command='cd /opt/retailsync && python modern_pipeline.py',
        )

        run_comparison = BashOperator(
            task_id='compare_legacy_vs_modern',
            bash_command='cd /opt/retailsync && python pipeline_comparison.py',
        )

        end = EmptyOperator(task_id='end')

        # DAG dependency chain
        start >> generate_data >> run_legacy >> run_dq >> run_modern >> run_comparison >> end
else:
    print("Airflow not installed — DAG definition shown for reference only.")
    print("Install with: pip install apache-airflow")
