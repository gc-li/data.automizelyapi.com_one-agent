# !/usr/bin/env python
# encoding: utf-8
"""
@Author: xs.wu
@File: gcs.py
@Time: 2023/04/03
@Desc: GCS 相关工具
"""
import os

from google.cloud import storage
from core.utils.log import LogUtil


def list_blobs(project_id, bucket_name, blob_prefix=None):
    """List all the blobs in a Google Cloud Storage bucket.

    Args:
        project_id (str): The ID of the Google Cloud project.
        bucket_name (str): The name of the bucket.
        blob_prefix (str, optional): The prefix of the blob names to filter. Defaults to None.

    Returns:
        list: A list of blob names.
    """

    blob_names = []
    storage_client = storage.Client(project=project_id)
    if blob_prefix:
        blobs = storage_client.list_blobs(bucket_name, prefix=blob_prefix)
    else:
        blobs = storage_client.list_blobs(bucket_name)
    for blob in blobs:
        if not blob.name.endswith("/"):
            blob_names.append(blob.name)

    return blob_names


def upload_file(project_id, bucket_name, blob_name, file_name):
    """Upload a file to Google Cloud Storage.

    Args:
        project_id (str): The ID of the Google Cloud project.
        bucket_name (str): The name of the bucket in Google Cloud Storage.
        blob_name (str): The name of the blob (file) in the bucket.
        file_name (str): The local file path of the file to be uploaded.
    """

    storage_client = storage.Client(project=project_id)
    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(blob_name)
    blob.upload_from_filename("{}".format(file_name))
    LogUtil.info("File {} uploaded to {}.".format(file_name, blob_name))


def download_file(project_id, bucket_name, blob_name, file_name):
    """Download a file from Google Cloud Storage.

    Args:
        project_id (str): The ID of the Google Cloud project.
        bucket_name (str): The name of the bucket in Google Cloud Storage.
        blob_name (str): The name of the blob (file) to download.
        file_name (str): The local file name to save the downloaded file.
    """

    storage_client = storage.Client(project=project_id)
    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(blob_name)
    if not os.path.exists(os.path.dirname(file_name)):
        os.makedirs(os.path.dirname(file_name))
    blob.download_to_filename(file_name)
    LogUtil.info(
        "Downloaded storage object {} from bucket {} to local file {}.".format(blob_name, bucket_name, file_name)
    )


def download_files(project_id, bucket_name, blob_prefix, dir_name):
    """Download files from a Google Cloud Storage bucket.

    Args:
        project_id (str): The ID of the Google Cloud project.
        bucket_name (str): The name of the bucket.
        blob_prefix (str): The prefix of the blobs to download.
        dir_name (str): The directory to save the downloaded files.
    """

    blobs = list_blobs(project_id, bucket_name, blob_prefix)
    for blob in blobs:
        blob_suffix = blob[blob.find(blob_prefix) + len(blob_prefix) + 1 :]
        file_path = os.path.join(dir_name, blob_suffix)
        download_file(project_id, bucket_name, blob, file_path)


def move_file(project_id, source_bucket_name, source_blob_name, destination_bucket_name, destination_blob_name):
    """Move a file from one Google Cloud Storage bucket to another.

    Args:
        project_id (str): The ID of the Google Cloud project.
        source_bucket_name (str): The name of the source bucket.
        source_blob_name (str): The name of the source blob.
        destination_bucket_name (str): The name of the destination bucket.
        destination_blob_name (str): The name of the destination blob.
    """

    storage_client = storage.Client(project_id)
    source_bucket = storage_client.bucket(source_bucket_name)
    source_blob = source_bucket.blob(source_blob_name)
    destination_bucket = storage_client.bucket(destination_bucket_name)
    blob_copy = source_bucket.copy_blob(source_blob, destination_bucket, destination_blob_name)
    source_bucket.delete_blob(source_blob_name)
    LogUtil.info(
        "Blob {} in bucket {} moved to blob {} in bucket {}.".format(
            source_blob.name,
            source_bucket.name,
            blob_copy.name,
            destination_bucket.name,
        )
    )


def delete_file(project_id, bucket_name, blob_name):
    """Delete a file from Google Cloud Storage.

    Args:
        project_id (str): The ID of the Google Cloud project.
        bucket_name (str): The name of the bucket where the file is stored.
        blob_name (str): The name of the file to be deleted.
    """

    storage_client = storage.Client(project=project_id)
    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(blob_name)
    blob.delete()
    LogUtil.info("Blob {} deleted.".format(blob_name))


def rename_file(project_id, bucket_name, source_blob_name, destination_blob_name):
    """Rename a file in Google Cloud Storage.

    Args:
        project_id (str): The ID of the Google Cloud project.
        bucket_name (str): The name of the bucket where the file is stored.
        source_blob_name (str): The name of the file to be renamed.
        destination_blob_name (str): The new name of the file.
    """

    storage_client = storage.Client(project=project_id)
    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(source_blob_name)
    new_blob = bucket.rename_blob(blob, destination_blob_name)
    LogUtil.info("Blob {} has been renamed to {}".format(blob.name, new_blob.name))


def check_file(project_id, bucket_name, blob_name):
    """Check if a file exists in Google Cloud Storage.

    Args:
        project_id (str): The ID of the Google Cloud project.
        bucket_name (str): The name of the bucket where the file is stored.
        blob_name (str): The name of the file to be checked.

    Returns:
        bool: True if the file exists, False otherwise.
    """

    storage_client = storage.Client(project=project_id)
    bucket = storage_client.get_bucket(bucket_name)
    blob = bucket.blob(blob_name)
    status = blob.exists()

    return status


def get_metadata(project_id, bucket_name, blob_name):
    """Get metadata of a file in Google Cloud Storage.

    Args:
        project_id (str): The ID of the Google Cloud project.
        bucket_name (str): The name of the bucket where the file is stored.
        blob_name (str): The name of the file.

    Returns:
        dict: A dictionary containing the metadata of the file.
    """

    storage_client = storage.Client(project=project_id)
    bucket = storage_client.bucket(bucket_name)
    blob = bucket.get_blob(blob_name)

    return blob
