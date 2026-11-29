# Databricks notebook source
# Bronze load for one SEC quarter.
#
# Landing is shared. Publish is per environment.
#   s3://{landing_bucket}/raw/sec/{quarter}/{quarter}.zip
#   /Volumes/{catalog}/bronze/landing/sec/{quarter}/{quarter}.zip
#   s3://{publish_bucket}/{env}/sec/{quarter}/
#
# A job started by Databricks Asset Bundles fills the widgets.
# A manual run uses the dev defaults below.

# COMMAND ----------

import zipfile
from pathlib import Path

dbutils.widgets.text("catalog", "sec_dev")
dbutils.widgets.text("env", "dev")
dbutils.widgets.text("source_quarter", "2025q1")
dbutils.widgets.text("run_id", "manual")
dbutils.widgets.text("landing_bucket", "sec-filings-landing-477170635971")
dbutils.widgets.text("publish_bucket", "sec-filings-publish-477170635971")

catalog = dbutils.widgets.get("catalog")
env = dbutils.widgets.get("env")
source_quarter = dbutils.widgets.get("source_quarter")
run_id = dbutils.widgets.get("run_id")
landing_bucket = dbutils.widgets.get("landing_bucket")
publish_bucket = dbutils.widgets.get("publish_bucket")

source_file = f"s3://{landing_bucket}/raw/sec/{source_quarter}/{source_quarter}.zip"
publish_path = f"s3://{publish_bucket}/{env}/sec/{source_quarter}/"
src = f"/Volumes/{catalog}/bronze/landing/sec/{source_quarter}/{source_quarter}.zip"
out = f"/Volumes/{catalog}/bronze/landing/sec/{source_quarter}/unzipped"

print(source_file)
print(src)
print(publish_path)

Path(out).mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(src) as archive:
    archive.extractall(out)

# COMMAND ----------

from pyspark.sql.functions import current_timestamp, lit

files = ["sub", "tag", "pre", "num"]

for name in files:
    table = f"{catalog}.bronze.{name}"
    df = (
        spark.read
        .option("sep", "\t")
        .option("header", True)
        .option("multiLine", True)
        .csv(f"{out}/{name}.txt")
        .withColumn("source_file", lit(source_file))
        .withColumn("source_quarter", lit(source_quarter))
        .withColumn("publish_path", lit(publish_path))
        .withColumn("ingested_at", current_timestamp())
        .withColumn("run_id", lit(run_id))
    )
    writer = df.write.mode("overwrite").partitionBy("source_quarter")
    if spark.catalog.tableExists(table):
        writer = writer.option("replaceWhere", f"source_quarter = '{source_quarter}'")
    writer.saveAsTable(table)
    print(name, df.count())
