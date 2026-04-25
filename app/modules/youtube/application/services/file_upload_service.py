import logging

import boto3
from botocore.config import Config as BotoConfig

from app.config import settings

logger = logging.getLogger("youtube.s3")

_SIX_MONTHS_SECONDS = 15_552_000


class FileUploadService:
    def __init__(self):
        kwargs: dict = {
            "aws_access_key_id": settings.s3_access_key,
            "aws_secret_access_key": settings.s3_secret_key,
            "region_name": settings.aws_region,
            "config": BotoConfig(signature_version="s3v4"),
        }
        if settings.s3_endpoint_url:
            kwargs["endpoint_url"] = settings.s3_endpoint_url

        self.client = boto3.client("s3", **kwargs)
        self.bucket = settings.s3_bucket_name

    def put_object(self, key: str, body: bytes, content_type: str) -> None:
        self.client.put_object(
            Bucket=self.bucket,
            Key=key,
            Body=body,
            ContentType=content_type,
        )
        logger.info("Uploaded %s to S3", key)

    def delete_object(self, key: str) -> None:
        self.client.delete_object(Bucket=self.bucket, Key=key)
        logger.info("Deleted %s from S3", key)

    def generate_presigned_url(
        self, key: str, expiration: int = _SIX_MONTHS_SECONDS
    ) -> str:
        return self.client.generate_presigned_url(
            "get_object",
            Params={"Bucket": self.bucket, "Key": key},
            ExpiresIn=expiration,
        )
