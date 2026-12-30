output "artifacts_bucket" {
  value = aws_s3_bucket.artifacts.bucket
}

output "log_group" {
  value = aws_cloudwatch_log_group.app.name
}

output "app_policy_arn" {
  value = aws_iam_policy.app.arn
}
