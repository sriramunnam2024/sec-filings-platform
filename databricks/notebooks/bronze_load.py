# Databricks notebook source
# Bronze load for one SEC Financial Statement Data Set quarter.
# Reads the vendor zip from the landing external volume and writes
# sub, tag, pre, and num as Delta tables in sec_dev.bronze.

# COMMAND ----------

import zipfile
from pathlib import Path

dbutils.widgets.text("run_id", "manual")
dbutils.widgets.text("source_quarter", "2025q1")

run_id = dbutils.widgets.get("run_id")
source_quarter = dbutils.widgets.get("source_quarter")
source_file = f"s3://sec-filings-landing-477170635971/raw/sec/{source_quarter}/{source_quarter}.zip"

src = f"/Volumes/sec_dev/bronze/landing/sec/{source_quarter}/{source_quarter}.zip"
out = f"/Volumes/sec_dev/bronze/landing/sec/{source_quarter}/unzipped"
Path(out).mkdir(parents=True, exist_ok=True)

with zipfile.ZipFile(src) as archive:
    archive.extractall(out)

# COMMAND ----------

from pyspark.sql.functions import current_timestamp, lit

files = ["sub", "tag", "pre", "num"]

for name in files:
    table = f"sec_dev.bronze.{name}"
    df = (
        spark.read
        .option("sep", "\t")
        .option("header", True)
        .option("multiLine", True)
        .csv(f"{out}/{name}.txt")
        .withColumn("source_file", lit(source_file))
        .withColumn("source_quarter", lit(source_quarter))
        .withColumn("ingested_at", current_timestamp())
        .withColumn("run_id", lit(run_id))
    )
    writer = df.write.mode("overwrite").partitionBy("source_quarter")
    if spark.catalog.tableExists(table):
        writer = writer.option("replaceWhere", f"source_quarter = '{source_quarter}'")
    writer.saveAsTable(table)
    print(name, df.count())
