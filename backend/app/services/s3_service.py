import uuid
from pathlib import Path

import boto3
from botocore.exceptions import ClientError, NoCredentialsError

from app.core.config import get_settings

settings = get_settings()


def _get_s3_client():
    kwargs: dict = {"region_name": settings.aws_default_region}

    # In local dev, point to LocalStack
    if not settings.is_production:
        kwargs["endpoint_url"] = "http://localstack:4566"
        kwargs["aws_access_key_id"] = settings.aws_access_key_id or "test"
        kwargs["aws_secret_access_key"] = settings.aws_secret_access_key or "test"
    else:
        kwargs["aws_access_key_id"] = settings.aws_access_key_id
        kwargs["aws_secret_access_key"] = settings.aws_secret_access_key

    return boto3.client("s3", **kwargs)


def generate_s3_key(owner_id: int, original_filename: str) -> str:
    ext = Path(original_filename).suffix.lower()
    unique_id = uuid.uuid4().hex
    return f"documents/{owner_id}/{unique_id}{ext}"


def upload_file(file_bytes: bytes, s3_key: str, content_type: str) -> bool:
    client = _get_s3_client()
    try:
        client.put_object(
            Bucket=settings.aws_s3_bucket_name,
            Key=s3_key,
            Body=file_bytes,
            ContentType=content_type,
        )
        return True
    except (ClientError, NoCredentialsError):
        return False


def generate_presigned_url(s3_key: str, expiry_seconds: int = 3600) -> str | None:
    client = _get_s3_client()
    try:
        return client.generate_presigned_url(
            "get_object",
            Params={"Bucket": settings.aws_s3_bucket_name, "Key": s3_key},
            ExpiresIn=expiry_seconds,
        )
    except (ClientError, NoCredentialsError):
        return None


def delete_file(s3_key: str) -> bool:
    client = _get_s3_client()
    try:
        client.delete_object(Bucket=settings.aws_s3_bucket_name, Key=s3_key)
        return True
    except (ClientError, NoCredentialsError):
        return False


def download_file(s3_key: str) -> bytes | None:
    client = _get_s3_client()
    try:
        response = client.get_object(Bucket=settings.aws_s3_bucket_name, Key=s3_key)
        return response["Body"].read()
    except (ClientError, NoCredentialsError):
        return None
