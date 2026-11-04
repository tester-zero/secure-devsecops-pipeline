
# ============================================================
# SecureCloud - AWS Lambda Application Infrastructure
# Region: ap-south-1 (Mumbai)
# AWS Profile: default
# ============================================================

# ------------------------------------------------------------
# 1. Terraform and AWS Provider Configuration
# ------------------------------------------------------------

terraform {
  required_version = ">= 1.5.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = ">= 5.0, < 7.0"
    }
  }
}

provider "aws" {
  region  = "ap-south-1"
  profile = "default"
}

# ------------------------------------------------------------
# 2. Retrieve AWS Account Identity
# ------------------------------------------------------------

data "aws_caller_identity" "current" {}

# ------------------------------------------------------------
# 3. Retrieve Existing ECR Container Image
# ------------------------------------------------------------

data "aws_ecr_image" "securecloud" {
  repository_name = "securecloud"
  image_tag       = "1.1-lambda-amd64"
}

# ------------------------------------------------------------
# 4. Lambda Execution IAM Role
# ------------------------------------------------------------

resource "aws_iam_role" "securecloud_lambda" {
  name = "securecloud-lambda-execution-role"

  # Trust policy: allow AWS Lambda to assume this role.
  assume_role_policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Effect = "Allow"

        Principal = {
          Service = "lambda.amazonaws.com"
        }

        Action = "sts:AssumeRole"
      }
    ]
  })

  tags = {
    Project     = "SecureCloud"
    Environment = "Development"
    ManagedBy   = "Terraform"
  }
}

# ------------------------------------------------------------
# 5. CloudWatch Log Group
# ------------------------------------------------------------

resource "aws_cloudwatch_log_group" "securecloud" {
  name              = "/aws/lambda/securecloud"
  retention_in_days = 14

  tags = {
    Project     = "SecureCloud"
    Environment = "Development"
    ManagedBy   = "Terraform"
  }
}

# ------------------------------------------------------------
# 6. Least-Privilege CloudWatch Logging Policy
# ------------------------------------------------------------

resource "aws_iam_role_policy" "securecloud_logging" {
  name = "securecloud-cloudwatch-logging"
  role = aws_iam_role.securecloud_lambda.id

  policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Effect = "Allow"

        Action = [
          "logs:CreateLogStream",
          "logs:PutLogEvents"
        ]

        Resource = "${aws_cloudwatch_log_group.securecloud.arn}:*"
      }
    ]
  })
}

# ------------------------------------------------------------
# 7. AWS Lambda Function
# ------------------------------------------------------------

resource "aws_lambda_function" "securecloud" {
  function_name = "securecloud"

  role = aws_iam_role.securecloud_lambda.arn

  # Deploy using the ECR container image.
  package_type = "Image"
  image_uri    = data.aws_ecr_image.securecloud.image_uri

  # Compute configuration.
  memory_size = 512
  timeout     = 30

  architectures = ["x86_64"]

  # Application environment variables.
  environment {
    variables = {
      APP_ENV     = "production"
      APP_VERSION = "1.0.0"
      PORT        = "5000"
    }
  }

  # Ensure logging resources exist before Lambda creation.
  depends_on = [
    aws_iam_role_policy.securecloud_logging,
    aws_cloudwatch_log_group.securecloud
  ]

  tags = {
    Project     = "SecureCloud"
    Environment = "Development"
    ManagedBy   = "Terraform"
  }
}

# ------------------------------------------------------------
# 8. Secure Lambda Function URL
# ------------------------------------------------------------

resource "aws_lambda_function_url" "securecloud" {
  function_name      = aws_lambda_function.securecloud.function_name
  authorization_type = "AWS_IAM"

  cors {
    allow_origins = ["https://example.com"]
    allow_methods = ["GET"]
    allow_headers = ["content-type", "authorization"]
    max_age       = 300
  }
}

# ------------------------------------------------------------
# 9. Lambda Function URL Invocation Permissions
# ------------------------------------------------------------

# Permit principals from this AWS account to invoke through
# the authenticated Function URL, subject to their IAM policies.

resource "aws_lambda_permission" "function_url" {
  statement_id           = "AllowAccountFunctionUrlInvocation"
  action                 = "lambda:InvokeFunctionUrl"
  function_name          = aws_lambda_function.securecloud.function_name
  principal              = "arn:aws:iam::${data.aws_caller_identity.current.account_id}:root"
  function_url_auth_type = "AWS_IAM"
}

resource "aws_lambda_permission" "function_url_invoke" {
  statement_id  = "AllowAccountFunctionUrlInvoke"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.securecloud.function_name
  principal     = "arn:aws:iam::${data.aws_caller_identity.current.account_id}:root"

  invoked_via_function_url = true
}

# ------------------------------------------------------------
# 10. Terraform Outputs
# ------------------------------------------------------------

output "lambda_function_name" {
  description = "SecureCloud Lambda function name"
  value       = aws_lambda_function.securecloud.function_name
}

output "lambda_function_arn" {
  description = "SecureCloud Lambda function ARN"
  value       = aws_lambda_function.securecloud.arn
}

output "lambda_execution_role_arn" {
  description = "Lambda execution IAM role ARN"
  value       = aws_iam_role.securecloud_lambda.arn
}

output "cloudwatch_log_group_name" {
  description = "SecureCloud CloudWatch log group"
  value       = aws_cloudwatch_log_group.securecloud.name
}

output "lambda_image_uri" {
  description = "Exact ECR image URI used by Lambda"
  value       = data.aws_ecr_image.securecloud.image_uri
}

output "lambda_function_url" {
  description = "Authenticated SecureCloud HTTPS endpoint"
  value       = aws_lambda_function_url.securecloud.function_url
}
