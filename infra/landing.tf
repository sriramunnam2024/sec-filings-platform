resource "aws_s3_bucket" "landing" {
  bucket = "${var.name_prefix}-landing-${var.expected_account_id}"

  lifecycle {
    precondition {
      condition     = data.aws_caller_identity.current.account_id == var.expected_account_id
      error_message = "Refusing to apply. The CLI account does not match expected_account_id."
    }
  }
}

resource "aws_s3_bucket_versioning" "landing" {
  bucket = aws_s3_bucket.landing.id

  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_public_access_block" "landing" {
  bucket = aws_s3_bucket.landing.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_server_side_encryption_configuration" "landing" {
  bucket = aws_s3_bucket.landing.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

output "landing_bucket" {
  value = aws_s3_bucket.landing.bucket
}

resource "aws_s3_bucket" "publish" {
  bucket = "${var.name_prefix}-publish-${var.expected_account_id}"

  lifecycle {
    precondition {
      condition     = data.aws_caller_identity.current.account_id == var.expected_account_id
      error_message = "Refusing to apply. The CLI account does not match expected_account_id."
    }
  }
}

resource "aws_s3_bucket_versioning" "publish" {
  bucket = aws_s3_bucket.publish.id

  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_public_access_block" "publish" {
  bucket = aws_s3_bucket.publish.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_server_side_encryption_configuration" "publish" {
  bucket = aws_s3_bucket.publish.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

output "publish_bucket" {
  value = aws_s3_bucket.publish.bucket
}
