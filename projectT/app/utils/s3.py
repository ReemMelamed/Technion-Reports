import boto3
from botocore.client import Config
from app.core.config import settings


def get_s3_client():
    return boto3.client(
        "s3",
        endpoint_url=settings.S3_ENDPOINT,
        config=Config(signature_version="s3v4"),
    )


def upload_fileobj(file_obj, key: str) -> str:
    s3 = get_s3_client()
    s3.put_object(Bucket=settings.S3_BUCKET, Key=key, Body=file_obj)
    return key
