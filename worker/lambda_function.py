"""
AWS Lambda handler for asynchronous document processing.

Triggered by S3 events or SQS messages. Mirrors the logic in
backend/app/services/document_processor.py so the same code runs
both locally (USE_LOCAL_WORKER=true) and in production Lambda.
"""

import json
import logging
import os
import urllib.parse

import boto3

from processor import process_document

logger = logging.getLogger()
logger.setLevel(logging.INFO)

s3_client = boto3.client("s3")


def _update_document_status(document_id: int, status: str, result: dict | None = None) -> None:
    """Call back to the API to update document processing state."""
    import urllib.request

    api_url = os.environ.get("API_BASE_URL", "http://localhost:8000")
    api_key = os.environ.get("WORKER_API_KEY", "")

    payload = json.dumps({"status": status, **(result or {})}).encode()
    req = urllib.request.Request(
        f"{api_url}/api/v1/internal/documents/{document_id}/processing-result",
        data=payload,
        headers={"Content-Type": "application/json", "X-Worker-Key": api_key},
        method="PATCH",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            logger.info("Updated document %s → %s (HTTP %s)", document_id, status, resp.status)
    except Exception as exc:
        logger.error("Failed to update document %s: %s", document_id, exc)


def handler(event: dict, context: object) -> dict:
    """
    Supports two event shapes:
      1. Direct invocation: {"document_id": 42, "s3_bucket": "...", "s3_key": "..."}
      2. S3 event notification (put-object trigger)
    """
    logger.info("Event received: %s", json.dumps(event))

    # ── Normalise event ───────────────────────────────────────────────────────
    if "document_id" in event:
        # Direct invocation from API
        document_id = event["document_id"]
        bucket = event["s3_bucket"]
        key = event["s3_key"]
        content_type = event.get("content_type", "application/octet-stream")
        filename = event.get("filename", key.split("/")[-1])
    elif "Records" in event:
        # S3 trigger
        record = event["Records"][0]
        bucket = record["s3"]["bucket"]["name"]
        key = urllib.parse.unquote_plus(record["s3"]["object"]["key"])
        document_id = None
        content_type = "application/octet-stream"
        filename = key.split("/")[-1]
    else:
        logger.error("Unknown event shape")
        return {"statusCode": 400, "body": "Unknown event shape"}

    # ── Download file from S3 ─────────────────────────────────────────────────
    logger.info("Downloading s3://%s/%s", bucket, key)
    try:
        response = s3_client.get_object(Bucket=bucket, Key=key)
        file_bytes = response["Body"].read()
        content_type = response.get("ContentType", content_type)
    except Exception as exc:
        logger.error("Failed to download from S3: %s", exc)
        if document_id:
            _update_document_status(document_id, "failed", {"error_message": str(exc)})
        return {"statusCode": 500, "body": str(exc)}

    # ── Process document ──────────────────────────────────────────────────────
    logger.info("Processing %s (%s bytes, %s)", filename, len(file_bytes), content_type)
    try:
        result = process_document(file_bytes, content_type, filename)
        logger.info("Processing complete: %d words, %d pages", result.word_count, result.page_count)
    except Exception as exc:
        logger.error("Processing failed: %s", exc)
        if document_id:
            _update_document_status(document_id, "failed", {"error_message": str(exc)})
        return {"statusCode": 500, "body": str(exc)}

    # ── Report result ─────────────────────────────────────────────────────────
    if document_id:
        _update_document_status(
            document_id,
            "completed",
            {
                "extracted_text": result.extracted_text,
                "page_count": result.page_count,
                "word_count": result.word_count,
                "language": result.language,
                "summary": result.summary,
            },
        )

    return {
        "statusCode": 200,
        "body": json.dumps({
            "document_id": document_id,
            "page_count": result.page_count,
            "word_count": result.word_count,
            "language": result.language,
        }),
    }
