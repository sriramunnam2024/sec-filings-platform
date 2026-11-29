variable "aws_region" {
  type        = string
  description = "Region for the dev landing bucket."
}

variable "expected_account_id" {
  type        = string
  description = "Apply fails when the CLI is authenticated to any other account."
}

variable "name_prefix" {
  type        = string
  description = "Prefix for resource names. The landing bucket is <prefix>-landing-<account id>."
}
