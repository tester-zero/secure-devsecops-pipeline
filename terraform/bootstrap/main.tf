
# ------------------------------------------
# SecureCloud - Terraform Bootstrap
# AWS ECR Repository
# ------------------------------------------

# 1. Terraform configuration
terraform {
  required_version = ">= 1.5.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = ">= 5.0, < 7.0"
    }
  }
}

# 2. AWS provider configuration
provider "aws" {
  region  = "ap-south-1"
  profile = "default"
}

# 3. Create private ECR repository
resource "aws_ecr_repository" "securecloud" {
  name                 = "securecloud"
  image_tag_mutability = "IMMUTABLE"
  force_delete         = false

  # Enable vulnerability scanning on image push
  image_scanning_configuration {
    scan_on_push = true
  }

  # Enable encryption at rest
  encryption_configuration {
    encryption_type = "AES256"
  }

  tags = {
    Project     = "SecureCloud"
    Environment = "Development"
    ManagedBy   = "Terraform"
  }
}

# 4. Output repository information
output "ecr_repository_name" {
  description = "ECR repository name"
  value       = aws_ecr_repository.securecloud.name
}

output "ecr_repository_url" {
  description = "ECR repository URL"
  value       = aws_ecr_repository.securecloud.repository_url
}

output "ecr_repository_arn" {
  description = "ECR repository ARN"
  value       = aws_ecr_repository.securecloud.arn
}
