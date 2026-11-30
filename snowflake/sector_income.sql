USE WAREHOUSE COMPUTE_WH;
USE DATABASE GOLD_DEV;

CREATE OR REPLACE VIEW SEC.SECTOR_INCOME AS
SELECT
  f.source_quarter,
  c.sic,
  f.fy,
  f.fp,
  f.qtrs,
  f.tag,
  SUM(f.amount) AS amount,
  COUNT(DISTINCT f.cik) AS companies
FROM SEC.USD_FACT AS f
JOIN SEC.COMPANY AS c
  ON f.cik = c.cik
 AND f.source_quarter = c.source_quarter
WHERE f.tag IN (
    'RevenueFromContractWithCustomerExcludingAssessedTax',
    'Revenues',
    'OperatingIncomeLoss'
  )
  AND f.qtrs IN ('1', '4')
GROUP BY
  f.source_quarter,
  c.sic,
  f.fy,
  f.fp,
  f.qtrs,
  f.tag;

SELECT tag, qtrs, COUNT(*) AS groups, SUM(companies) AS company_rows
FROM SEC.SECTOR_INCOME
GROUP BY tag, qtrs
ORDER BY tag, qtrs;
