"""Simple storage helpers for hot/cold storage.

This module provides lightweight functions to write Pandas DataFrames
to a hot local path (Parquet partitioned by date) and to copy files to
MinIO/S3 for cold storage. These are stubs for prototyping.
"""
import os
from datetime import datetime
import pandas as pd

def write_hot_parquet(df: pd.DataFrame, base_path: str = "data/hot"):
    """Write dataframe as parquet partitioned by date under base_path."""
    date = datetime.utcnow().strftime("%Y-%m-%d")
    out_dir = os.path.join(base_path, f"date={date}")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"batch_{int(datetime.utcnow().timestamp())}.parquet")
    df.to_parquet(out_path, compression="zstd")
    return out_path


def push_to_minio(local_path: str, bucket: str = "qinsight-cold", object_key: str = None):
    """Placeholder: copy file to object storage. In real usage use MinIO boto3 or minio client."""
    # This is a stub. Replace with minio.Minio client code in production.
    if object_key is None:
        object_key = os.path.basename(local_path)
    # Example: upload local_path -> s3://bucket/object_key
    return f"s3://{bucket}/{object_key}"
