"""AWS S3 file upload/download utilities."""

import io
import uuid
from typing import Optional

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

from app.config import get_settings

settings = get_settings()

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}
MAGIC_BYTES = {
    b"\xff\xd8\xff": "image/jpeg",
    b"\x89PNG": "image/png",
    b"RIFF": "image/webp",
    b"GIF8": "image/gif",
}


def get_s3_client():
    """Create an S3 client."""
    return boto3.client(
        "s3",
        region_name=settings.AWS_REGION,
        aws_access_key_id=settings.AWS_ACCESS_KEY_ID or None,
        aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY or None,
        config=Config(signature_version="s3v4"),
    )


def validate_image_file(content: bytes, content_type: str) -> bool:
    """Validate image file by MIME type and magic bytes."""
    if content_type not in ALLOWED_IMAGE_TYPES:
        return False
    # Check magic bytes
    for magic, mime in MAGIC_BYTES.items():
        if content[:len(magic)] == magic:
            return True
    return False


async def upload_file_to_s3(
    content: bytes,
    content_type: str,
    folder: str = "profiles",
    filename: Optional[str] = None,
) -> str:
    """Upload file to S3 and return the URL."""
    if not filename:
        ext = content_type.split("/")[-1]
        if ext == "jpeg":
            ext = "jpg"
        filename = f"{uuid.uuid4().hex}.{ext}"
    
    key = f"{folder}/{filename}"
    client = get_s3_client()
    
    client.upload_fileobj(
        io.BytesIO(content),
        settings.S3_BUCKET_NAME,
        key,
        ExtraArgs={
            "ContentType": content_type,
            "CacheControl": "max-age=31536000",
        },
    )
    
    return f"https://{settings.S3_BUCKET_NAME}.s3.{settings.AWS_REGION}.amazonaws.com/{key}"


def generate_presigned_upload_url(
    key: str,
    content_type: str,
    expires_in: int | None = None,
) -> dict:
    """Generate a presigned URL for client-side upload."""
    client = get_s3_client()
    expires_in = expires_in or settings.S3_PRESIGNED_URL_EXPIRY
    
    url = client.generate_presigned_url(
        "put_object",
        Params={
            "Bucket": settings.S3_BUCKET_NAME,
            "Key": key,
            "ContentType": content_type,
        },
        ExpiresIn=expires_in,
    )
    return {"upload_url": url, "key": key}


def delete_s3_file(key: str) -> bool:
    """Delete a file from S3."""
    try:
        client = get_s3_client()
        client.delete_object(Bucket=settings.S3_BUCKET_NAME, Key=key)
        return True
    except ClientError:
        return False
