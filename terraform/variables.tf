variable "aws_region" {
  description = "AWS region for all resources"
  type        = string
  default     = "us-east-1"
}

variable "environment" {
  description = "Deployment environment (development, staging, production)"
  type        = string
  default     = "development"

  validation {
    condition     = contains(["development", "staging", "production"], var.environment)
    error_message = "environment must be one of: development, staging, production"
  }
}

variable "project_name" {
  description = "Short name used in resource naming"
  type        = string
  default     = "doc-intelligence"
}

variable "s3_bucket_name" {
  description = "Globally unique S3 bucket name for document storage"
  type        = string
}

variable "lambda_memory_mb" {
  description = "Lambda function memory in MB"
  type        = number
  default     = 512
}

variable "lambda_timeout_seconds" {
  description = "Lambda function timeout in seconds"
  type        = number
  default     = 300
}

variable "api_base_url" {
  description = "Base URL of the FastAPI backend (for Lambda callbacks)"
  type        = string
  default     = ""
}

variable "worker_api_key" {
  description = "Secret key for Lambda → API authentication"
  type        = string
  sensitive   = true
  default     = ""
}
