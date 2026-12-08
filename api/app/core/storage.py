"""Kho ảnh MinIO (S3). Bucket đọc công khai nhưng MinIO chỉ nằm trong mạng Docker; trình duyệt lấy ảnh qua web-core ở /media/<key>."""

import io
import json

from minio import Minio

from .config import settings

client = Minio(settings.minio_endpoint, access_key=settings.minio_access_key, secret_key=settings.minio_secret_key, secure=False)
_ready = False


def _ensure_bucket() -> None:
    """Tạo bucket + quyền đọc công khai ở lần ghi đầu tiên (không làm lúc khởi động để MinIO chậm không chặn đăng nhập)."""
    global _ready
    if _ready:
        return
    b = settings.minio_bucket
    if not client.bucket_exists(b):
        client.make_bucket(b)
    client.set_bucket_policy(b, json.dumps({"Version": "2012-10-17", "Statement": [{
        "Effect": "Allow", "Principal": {"AWS": ["*"]}, "Action": ["s3:GetObject"], "Resource": [f"arn:aws:s3:::{b}/*"]}]}))
    _ready = True


def put(key: str, data: bytes, content_type: str) -> None:
    _ensure_bucket()
    client.put_object(settings.minio_bucket, key, io.BytesIO(data), len(data), content_type=content_type)


def remove(key: str) -> None:
    client.remove_object(settings.minio_bucket, key)


def sniff_image(data: bytes) -> tuple[str, str] | None:
    """Nhận dạng theo nội dung (không tin Content-Type client gửi) -> (content_type, đuôi file)."""
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg", ".jpg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png", ".png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp", ".webp"
    return None
