"""Helpers for Google Cloud Storage operations."""

import json
from typing import Any

from google.cloud import storage


def upload_ndjson_to_gcs(
    bucket_name: str,
    blob_name: str,
    records: list[dict[str, Any]],
    project_id: str | None = None,
) -> str:
    """Upload a list of dicts as a Newline-Delimited JSON file to GCS.

    Args:
        bucket_name: The GCS bucket name.
        blob_name: The destination blob path inside the bucket.
        records: The list of dict records to serialize.
        project_id: Optional GCP project ID for the storage client.

    Returns:
        The GCS URI of the uploaded file (gs://bucket/blob).
    """
    ndjson_content = "\n".join(
        json.dumps(record, ensure_ascii=False) for record in records
    )
    client = storage.Client(project=project_id)
    bucket = client.bucket(bucket_name)
    blob = bucket.blob(blob_name)
    blob.upload_from_string(ndjson_content, content_type="application/json")
    return f"gs://{bucket_name}/{blob_name}"


def upload_string_to_gcs(
    bucket_name: str,
    blob_name: str,
    content: str,
    content_type: str = "application/json",
    project_id: str | None = None,
) -> str:
    """Upload raw string content to GCS.

    Args:
        bucket_name: The GCS bucket name.
        blob_name: The destination blob path inside the bucket.
        content: The string content to upload.
        content_type: MIME type of the content.
        project_id: Optional GCP project ID for the storage client.

    Returns:
        The GCS URI of the uploaded file (gs://bucket/blob).
    """
    client = storage.Client(project=project_id)
    bucket = client.bucket(bucket_name)
    blob = bucket.blob(blob_name)
    blob.upload_from_string(content, content_type=content_type)
    return f"gs://{bucket_name}/{blob_name}"