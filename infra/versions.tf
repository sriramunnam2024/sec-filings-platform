terraform {
  required_version = ">= 1.5"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  # Bucket and lock table come from backend.hcl, which is not committed.
  # Copy backend.hcl.example to backend.hcl and fill in this account.
  backend "s3" {}
}
