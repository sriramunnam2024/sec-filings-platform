# Databricks notebook source
# Bronze load for one SEC Financial Statement Data Set quarter.
# Reads the vendor zip from the landing external volume and writes
# sub, tag, pre, and num as Delta tables in sec_dev.bronze.

# COMMAND ----------

import zipfile
from pathlib import Path

src = "/Volumes/sec_dev/bronze/landing/sec/2025q1/2025q1.zip"
out = "/Volumes/sec_dev/bronze/landing/sec/2025q1/unzipped"
Path(out).mkdir(parents=True, exist_ok=True)

with zipfile.ZipFile(src) as archive:
    archive.extractall(out)

# COMMAND ----------

files = ["sub", "tag", "pre", "num"]

for name in files:
    df = (
        spark.read
        .option("sep", "\t")
        .option("header", True)
        .option("multiLine", True)
        .csv(f"{out}/{name}.txt")
    )
    df.write.mode("overwrite").saveAsTable(f"sec_dev.bronze.{name}")
    print(name, df.count())
