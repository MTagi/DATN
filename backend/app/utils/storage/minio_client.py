from __future__ import annotations

from io import BytesIO
from typing import Optional

import json
import logging

from minio import Minio

from app.utils.config.settings import settings


def _strip_scheme(endpoint: str) -> str:
    if endpoint.startswith("http://"):
        return endpoint[len("http://") :]
    if endpoint.startswith("https://"):
        return endpoint[len("https://") :]
    return endpoint


def _get_public_base() -> str:
    if settings.minio_public_url:
        return settings.minio_public_url.rstrip("/")
    if getattr(settings, "frontend_base_url", None):
        return f"{settings.frontend_base_url.rstrip('/')}/media"
    scheme = "https" if settings.minio_secure else "http"
    return f"{scheme}://{_strip_scheme(settings.minio_endpoint)}"


def get_minio_client() -> Minio:
    endpoint = _strip_scheme(settings.minio_endpoint)
    if not endpoint:
        raise ValueError("MINIO_ENDPOINT is not configured")
    return Minio(
        endpoint,
        access_key=settings.minio_access_key,
        secret_key=settings.minio_secret_key,
        secure=settings.minio_secure,
    )


def _public_read_policy(bucket_name: str) -> str:
    policy = {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Effect": "Allow",
                "Principal": {"AWS": ["*"]},
                "Action": ["s3:GetObject"],
                "Resource": [f"arn:aws:s3:::{bucket_name}/*"],
            }
        ],
    }
    return json.dumps(policy)


def ensure_bucket(client: Minio, bucket_name: str) -> None:
    if not client.bucket_exists(bucket_name):
        client.make_bucket(bucket_name)
    if settings.minio_public_read:
        try:
            client.set_bucket_policy(bucket_name, _public_read_policy(bucket_name))
        except Exception as exc:
            logging.getLogger(__name__).warning("Failed to set bucket policy: %s", exc)


def upload_bytes(
    data: bytes,
    object_name: str,
    content_type: Optional[str] = None,
) -> str:
    client = get_minio_client()
    ensure_bucket(client, settings.minio_bucket)
    client.put_object(
        settings.minio_bucket,
        object_name,
        data=BytesIO(data),
        length=len(data),
        content_type=content_type or "application/octet-stream",
    )
    public_base = _get_public_base()
    return f"{public_base}/{settings.minio_bucket}/{object_name}"
