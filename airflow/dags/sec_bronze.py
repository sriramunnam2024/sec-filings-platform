from datetime import datetime
import json
import os
import time
import urllib.parse
import urllib.request

from airflow import DAG
from airflow.operators.python import PythonOperator


def _call(path, body=None):
    host = os.environ["DATABRICKS_HOST"].rstrip("/")
    token = os.environ["DATABRICKS_TOKEN"]
    data = None if body is None else json.dumps(body).encode()
    method = "GET" if body is None else "POST"
    request = urllib.request.Request(
        host + path,
        data=data,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        method=method,
    )
    with urllib.request.urlopen(request) as response:
        return json.load(response)


def trigger_bronze():
    job_id = int(os.environ["DATABRICKS_JOB_ID"])
    started = _call("/api/2.1/jobs/run-now", {"job_id": job_id})
    run_id = started["run_id"]
    while True:
        query = urllib.parse.urlencode({"run_id": run_id})
        info = _call(f"/api/2.1/jobs/runs/get?{query}")
        life_cycle = info["state"]["life_cycle_state"]
        if life_cycle in ("TERMINATED", "SKIPPED", "INTERNAL_ERROR"):
            result = info["state"].get("result_state")
            if result != "SUCCESS":
                raise RuntimeError(str(info["state"]))
            return
        time.sleep(30)


def load_snowflake():
    import snowflake.connector

    sql_path = "/opt/airflow/sql/reload_gold.sql"
    with open(sql_path, encoding="utf-8") as handle:
        script = handle.read()
    connection = snowflake.connector.connect(
        account=os.environ["SNOWFLAKE_ACCOUNT"],
        user=os.environ["SNOWFLAKE_USER"],
        password=os.environ["SNOWFLAKE_PASSWORD"],
        role="ACCOUNTADMIN",
        warehouse="COMPUTE_WH",
        database="GOLD_DEV",
        schema="SEC",
    )
    try:
        cursor = connection.cursor()
        for statement in script.split(";"):
            statement = statement.strip()
            if statement:
                cursor.execute(statement)
    finally:
        connection.close()


with DAG(
    dag_id="sec_bronze",
    start_date=datetime(2026, 11, 30),
    schedule=None,
    catchup=False,
) as dag:
    databricks_job = PythonOperator(
        task_id="databricks_job",
        python_callable=trigger_bronze,
    )
    snowflake_load = PythonOperator(
        task_id="snowflake_load",
        python_callable=load_snowflake,
    )
    databricks_job >> snowflake_load
