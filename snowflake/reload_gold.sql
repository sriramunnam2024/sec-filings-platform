USE WAREHOUSE COMPUTE_WH;
USE DATABASE GOLD_DEV;
CREATE SCHEMA IF NOT EXISTS SEC;

CREATE OR REPLACE FILE FORMAT SEC.PARQUET_FF TYPE = PARQUET;

CREATE OR REPLACE STAGE SEC.PUBLISH_2025Q1
  URL = 's3://sec-filings-publish-477170635971/dev/sec/2025q1/'
  STORAGE_INTEGRATION = sec_publish
  FILE_FORMAT = SEC.PARQUET_FF;

CREATE OR REPLACE TABLE SEC.FILING (
  adsh STRING, cik STRING, name STRING, sic STRING, form STRING,
  period STRING, fy STRING, fp STRING, filed STRING, accepted STRING,
  afs STRING, source_file STRING, source_quarter STRING, publish_path STRING,
  ingested_at TIMESTAMP_NTZ, run_id STRING
);

COPY INTO SEC.FILING
FROM (
  SELECT $1:adsh::STRING, $1:cik::STRING, $1:name::STRING, $1:sic::STRING,
         $1:form::STRING, $1:period::STRING, $1:fy::STRING, $1:fp::STRING,
         $1:filed::STRING, $1:accepted::STRING, $1:afs::STRING,
         $1:source_file::STRING, $1:source_quarter::STRING, $1:publish_path::STRING,
         $1:ingested_at::TIMESTAMP_NTZ, $1:run_id::STRING
  FROM @SEC.PUBLISH_2025Q1/filing/
)
PATTERN = '.*\\.parquet'
FILE_FORMAT = (FORMAT_NAME = 'SEC.PARQUET_FF');

CREATE OR REPLACE TABLE SEC.COMPANY (
  cik STRING, name STRING, sic STRING, afs STRING,
  source_file STRING, source_quarter STRING, publish_path STRING,
  ingested_at TIMESTAMP_NTZ, run_id STRING
);

COPY INTO SEC.COMPANY
FROM (
  SELECT $1:cik::STRING, $1:name::STRING, $1:sic::STRING, $1:afs::STRING,
         $1:source_file::STRING, $1:source_quarter::STRING, $1:publish_path::STRING,
         $1:ingested_at::TIMESTAMP_NTZ, $1:run_id::STRING
  FROM @SEC.PUBLISH_2025Q1/company/
)
PATTERN = '.*\\.parquet'
FILE_FORMAT = (FORMAT_NAME = 'SEC.PARQUET_FF');

CREATE OR REPLACE TABLE SEC.USD_FACT (
  adsh STRING, cik STRING, sic STRING, form STRING, fp STRING, fy STRING,
  tag STRING, version STRING, ddate STRING, qtrs STRING, amount DOUBLE,
  source_file STRING, source_quarter STRING, publish_path STRING,
  ingested_at TIMESTAMP_NTZ, run_id STRING
);

COPY INTO SEC.USD_FACT
FROM (
  SELECT $1:adsh::STRING, $1:cik::STRING, $1:sic::STRING, $1:form::STRING,
         $1:fp::STRING, $1:fy::STRING, $1:tag::STRING, $1:version::STRING,
         $1:ddate::STRING, $1:qtrs::STRING, $1:amount::DOUBLE,
         $1:source_file::STRING, $1:source_quarter::STRING, $1:publish_path::STRING,
         $1:ingested_at::TIMESTAMP_NTZ, $1:run_id::STRING
  FROM @SEC.PUBLISH_2025Q1/usd_fact/
)
PATTERN = '.*\\.parquet'
FILE_FORMAT = (FORMAT_NAME = 'SEC.PARQUET_FF');

SELECT 'filing' AS table_name, COUNT(*) AS row_count FROM SEC.FILING
UNION ALL SELECT 'company', COUNT(*) FROM SEC.COMPANY
UNION ALL SELECT 'usd_fact', COUNT(*) FROM SEC.USD_FACT;
