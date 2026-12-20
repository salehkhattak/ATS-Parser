import re
from pathlib import Path
from typing import Any

import boto3
from botocore.exceptions import ClientError

from app.core.config import get_settings
from app.core.logging import logger

SAFE_KEY_PATTERN = re.compile(r"^resumes/[a-zA-Z0-9\-]+/[a-zA-Z0-9\-_.]+\.(pdf|docx)$")


class ObjectStorageService:
    """Secure S3-compatible (MinIO / AWS S3) and isolated local object storage service."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self._s3_client: Any = None

    def _validate_key(self, storage_key: str) -> str:
        normalized = storage_key.strip().lstrip("/")
        if ".." in normalized or not SAFE_KEY_PATTERN.match(normalized):
            raise ValueError("Invalid or unsafe storage key.")
        return normalized

    def _get_s3(self) -> Any:
        if self._s3_client is None:
            self._s3_client = boto3.client(
                "s3",
                endpoint_url=self.settings.s3_endpoint_url,
                aws_access_key_id=self.settings.s3_access_key,
                aws_secret_access_key=self.settings.s3_secret_key,
                region_name=self.settings.s3_region,
            )
            try:
                self._s3_client.head_bucket(Bucket=self.settings.s3_bucket_name)
            except ClientError:
                self._s3_client.create_bucket(Bucket=self.settings.s3_bucket_name)
        return self._s3_client

    def _local_path(self, storage_key: str) -> Path:
        base = Path(self.settings.local_storage_path).resolve()
        target = (base / storage_key).resolve()
        if not str(target).startswith(str(base)):
            raise ValueError("Path traversal detected in storage key.")
        return target

    def put_bytes(self, storage_key: str, data: bytes, content_type: str) -> str:
        safe_key = self._validate_key(storage_key)
        if self.settings.storage_backend == "s3":
            client = self._get_s3()
            client.put_object(
                Bucket=self.settings.s3_bucket_name,
                Key=safe_key,
                Body=data,
                ContentType=content_type,
            )
        else:
            target = self._local_path(safe_key)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)

        logger.info("Stored document object key=%s size_bytes=%d", safe_key, len(data))
        return safe_key

    def get_bytes(self, storage_key: str) -> bytes:
        safe_key = self._validate_key(storage_key)
        if self.settings.storage_backend == "s3":
            client = self._get_s3()
            response = client.get_object(Bucket=self.settings.s3_bucket_name, Key=safe_key)
            return bytes(response["Body"].read())

        target = self._local_path(safe_key)
        if not target.is_file():
            raise FileNotFoundError(f"Stored object not found: {safe_key}")
        return target.read_bytes()

    def delete_object(self, storage_key: str) -> None:
        try:
            safe_key = self._validate_key(storage_key)
        except ValueError:
            return

        if self.settings.storage_backend == "s3":
            try:
                client = self._get_s3()
                client.delete_object(Bucket=self.settings.s3_bucket_name, Key=safe_key)
            except Exception as exc:
                logger.warning("Failed to delete S3 object key=%s err=%s", safe_key, type(exc).__name__)
        else:
            target = self._local_path(safe_key)
            if target.is_file():
                target.unlink()
        logger.info("Deleted document object key=%s", safe_key)


storage_service = ObjectStorageService()
