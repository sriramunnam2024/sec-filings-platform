# Databricks notebook source
# Silver build for one SEC quarter.
# Filing and company come from bronze.sub.
# usd_fact keeps consolidated parent-company USD amounts from bronze.num.
# A second quarter replaces only its own partition.

# COMMAND ----------

from pyspark.sql.functions import col, current_timestamp, desc, lit, row_number
from pyspark.sql.window import Window

dbutils.widgets.text("catalog", "sec_dev")
dbutils.widgets.text("source_quarter", "2025q1")
dbutils.widgets.text("run_id", "manual")

catalog = dbutils.widgets.get("catalog")
source_quarter = dbutils.widgets.get("source_quarter")
run_id = dbutils.widgets.get("run_id")

sub = spark.table(f"{catalog}.bronze.sub").where(col("source_quarter") == source_quarter)
num = spark.table(f"{catalog}.bronze.num").where(col("source_quarter") == source_quarter)

# COMMAND ----------

filing = sub.select(
    "adsh",
    "cik",
    "name",
    "sic",
    "form",
    "period",
    "fy",
    "fp",
    "filed",
    "accepted",
    "afs",
    "source_file",
    "source_quarter",
    "publish_path",
)

company_order = Window.partitionBy("cik", "source_quarter").orderBy(desc("filed"))
company = (
    filing.withColumn("row_num", row_number().over(company_order))
    .where(col("row_num") == 1)
    .select(
        "cik",
        "name",
        "sic",
        "afs",
        "source_file",
        "source_quarter",
        "publish_path",
    )
)

blank = (col("segments").isNull()) | (col("segments") == "")
parent = (col("coreg").isNull()) | (col("coreg") == "")
usd_fact = (
    num.where((col("uom") == "USD") & blank & parent)
    .join(filing.select("adsh", "cik", "sic", "form", "fp", "fy"), "adsh", "inner")
    .withColumn("amount", col("value").cast("double"))
    .select(
        "adsh",
        "cik",
        "sic",
        "form",
        "fp",
        "fy",
        "tag",
        "version",
        "ddate",
        "qtrs",
        "amount",
        "source_file",
        "source_quarter",
        "publish_path",
    )
)

# COMMAND ----------

def save_partition(df, table):
    stamped = (
        df.withColumn("ingested_at", current_timestamp())
        .withColumn("run_id", lit(run_id))
    )
    writer = stamped.write.mode("overwrite").partitionBy("source_quarter")
    if spark.catalog.tableExists(table):
        writer = writer.option("replaceWhere", f"source_quarter = '{source_quarter}'")
    writer.saveAsTable(table)
    print(table, stamped.count())

save_partition(filing, f"{catalog}.silver.filing")
save_partition(company, f"{catalog}.silver.company")
save_partition(usd_fact, f"{catalog}.silver.usd_fact")
