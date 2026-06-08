#!/bin/bash
# Runs inside LocalStack on first startup — creates the S3 bucket for local dev.
set -e

echo "Initializing LocalStack resources..."
awslocal s3 mb s3://doc-intelligence-local --region us-east-1
awslocal s3api put-bucket-versioning \
  --bucket doc-intelligence-local \
  --versioning-configuration Status=Enabled

echo "LocalStack S3 bucket ready: doc-intelligence-local"
