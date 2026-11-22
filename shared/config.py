"""Environment configuration for Cloud Functions."""

import os


def get_environment() -> str:
    """Return the current environment (dev, uat, prod).

    Reads from the ENV environment variable. Defaults to "dev".
    """
    return os.environ.get("ENV", "dev")


def get_project_id() -> str:
    """Return the current GCP project ID.

    Reads from the GCP_PROJECT environment variable.
    Falls back to GOOGLE_CLOUD_PROJECT if not set.
    """
    return os.environ.get(
        "GCP_PROJECT",
        os.environ.get("GOOGLE_CLOUD_PROJECT", ""),
    )


def get_bucket_name(base_name: str) -> str:
    """Return the full bucket name for the current environment.

    Args:
        base_name: The bucket base name (e.g. "gsheet-data-bucket").

    Returns:
        The full bucket name with environment suffix (e.g. "gsheet-data-bucket-dev").
    """
    return f"{base_name}-{get_environment()}"
