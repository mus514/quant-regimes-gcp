from google.cloud import secretmanager

def get_secret(project_id: str, secret_id: str, version: str = "latest") -> str:
    """Retrieve a secret value from Google Secret Manager.

    Args:
        project_id: The GCP project ID.
        secret_id: The secret identifier (e.g. "deltek-api-key-dev").
        version: The secret version to access. Defaults to "latest".

    Returns:
        The secret value as a decoded string.
    """
    client = secretmanager.SecretManagerServiceClient()
    name = f"projects/{project_id}/secrets/{secret_id}/versions/{version}"
    response = client.access_secret_version(request={"name": name})
    print(response)
    return response.payload.data.decode("utf-8")