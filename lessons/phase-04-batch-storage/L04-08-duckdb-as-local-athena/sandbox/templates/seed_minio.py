"""Seed MinIO bronze/orders bucket from local Parquet."""
from __future__ import annotations

from pathlib import Path

import boto3
from botocore.client import Config


def upload_dir(local_root: Path, bucket: str, prefix: str) -> None:
    s3 = boto3.client(
        "s3",
        endpoint_url="http://localhost:9000",
        aws_access_key_id="minioadmin",
        aws_secret_access_key="minioadmin",
        config=Config(signature_version="s3v4"),
    )
    try:
        s3.create_bucket(Bucket=bucket)
    except Exception:
        pass
    for p in local_root.rglob("*.parquet"):
        rel = p.relative_to(local_root)
        key = f"{prefix}/{rel.as_posix()}"
        s3.upload_file(str(p), bucket, key)
        print(f"uploaded s3://{bucket}/{key}")


if __name__ == "__main__":
    upload_dir(Path("./bronze/orders"), bucket="bronze", prefix="orders")
