# sec-filings-platform

Dev environment for a filings pipeline. One AWS account, one quarter of SEC data.

Account id, region, and resource names live in local files that Git ignores. Copy the examples and fill in this account:

```powershell
Copy-Item infra\backend.hcl.example infra\backend.hcl
Copy-Item infra\terraform.tfvars.example infra\terraform.tfvars
```

The dataset is the SEC Financial Statement Data Set, 2025 Q1. AWS access keys stay in the local AWS CLI config and are never committed.

Bronze and silver run in Databricks. Gold tables are materialized in Snowflake. Power BI reads the gold layer.

## Layout

```
infra/        Terraform for this account
databricks/   Asset Bundles: bronze, silver, and the S3 publish job
snowflake/    dbt models for the gold tables
ml/           SageMaker score and Bedrock brief
bi/           Power BI model notes
data/         Local landing folder. Gitignored.
```

Dev uses catalog `sec_dev` and Snowflake database `GOLD_DEV`, loaded from 2025 Q1 only.
