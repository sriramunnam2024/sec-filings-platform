# Databricks notebook source
# Publish one quarter of silver tables to the environment folder
# in the publish bucket.
#   /Volumes/{catalog}/silver/publish/sec/{quarter}/{table}
# The external volume must already point at s3://{publish_bucket}/{env}/

# COMMAND ----------

from pyspark.sql.functions import col

dbutils.widgets.text("catalog", "sec_dev")
dbutils.widgets.text("source_quarter", "2025q1")

catalog = dbutils.widgets.get("catalog")
source_quarter = dbutils.widgets.get("source_quarter")
base = f"/Volumes/{catalog}/silver/publish/sec/{source_quarter}"

tables = ["filing", "company", "usd_fact"]

for name in tables:
    df = spark.table(f"{catalog}.silver.{name}").where(col("source_quarter") == source_quarter)
    path = f"{base}/{name}"
    df.write.mode("overwrite").parquet(path)
    print(name, df.count(), path)
