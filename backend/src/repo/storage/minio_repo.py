import json
import os
import tempfile
from datetime import timedelta

import minio.error
from aiobotocore.session import get_session
from minio import Minio
from minio.deleteobjects import DeleteObject
from urllib3 import BaseHTTPResponse, HTTPHeaderDict

from src.infra.schemas.storage.minio_client import (
    MinioParams,
)
from src.repo.interface.i_storage_repo import IStorageRepo


class MinioRepo(IStorageRepo):

    def __init__(
        self,
        params: MinioParams,
        client: Minio,
    ):

        self.params = params
        self.client = client

    async def setup_bucket(
        self,
        bucket_name: str,
    ) -> bool:

        if not self.client.bucket_exists(bucket_name):
            self.client.make_bucket(bucket_name)
            self.client.set_bucket_policy(
                bucket_name,
                json.dumps(
                    {
                        "Version": "2012-10-17",
                        "Statement": [
                            {
                                "Effect": "Allow",
                                "Principal": {"AWS": ["*"]},
                                "Action": ["s3:GetBucketLocation", "s3:ListBucket"],
                                "Resource": [f"arn:aws:s3:::{bucket_name}"]
                            },
                            {
                                "Effect": "Allow",
                                "Principal": {"AWS": ["*"]},
                                "Action": ["s3:GetObject"],
                                "Resource": [f"arn:aws:s3:::{bucket_name}/*"]
                            }
                        ]
                    }
                ),
            )

    async def path_objects(
        self,
        bucket_name: str,
        path: str | None = None,
    ) -> list[str | None]:

        try:
            await self.setup_bucket(bucket_name)
            objects = self.client.list_objects(
                bucket_name=bucket_name,
                prefix=path,
                recursive=True,
            )
            return [ i.object_name for i in objects]
        except minio.error.S3Error as e:
            print(e)
            return []

    async def upload_object(
        self,
        bucket_name: str,
        path: str,
        file: tempfile.SpooledTemporaryFile | str,
        file_size: int | None = None,
        content_type: str | None = None,
    ) -> bool:

        try:
            await self.setup_bucket(bucket_name)
            if isinstance(file, tempfile.SpooledTemporaryFile):
                if file_size and content_type:
                    self.client.put_object(bucket_name, path, file, file_size, content_type)
                else:
                    return False
            elif isinstance(file, str):
                self.client.fput_object(bucket_name, path, file)

            return True
        except minio.error.S3Error as e:
            print(f"Error: {e}")
            return False

    async def get_object_stat(
        self,
        bucket_name: str,
        path: str,
    ) -> HTTPHeaderDict | None:

        try:
            await self.setup_bucket(bucket_name)
            return self.client.stat_object(bucket_name, path).metadata
        except minio.error.S3Error as e:
            print(f"Error: {e}")
            return None

    async def get_object(
        self,
        bucket_name: str,
        path: str,
    ) -> BaseHTTPResponse:

        try:
            await self.setup_bucket(bucket_name)
            return self.client.get_object(bucket_name, path)
        except minio.error.S3Error as e:
            print(f"Error: {e}")
            return False

    async def get_presigned_object(
        self,
        bucket_name: str,
        path: str,
    ) -> BaseHTTPResponse:

        try:
            await self.setup_bucket(bucket_name)
            return self.client.presigned_get_object(bucket_name, path, timedelta(hours=1))
        except minio.error.S3Error as e:
            print(f"Error: {e}")
            return False

    async def get_url(
        self,
        bucket_name: str,
        path: str,
    ) -> str:

        try:
            await self.setup_bucket(bucket_name)
            return self.client.get_presigned_url("GET", bucket_name, path)
        except minio.error.S3Error as e:
            print(f"Error: {e}")
            return False

    async def delete_object(
        self,
        bucket_name: str,
        path: str,
    ) -> bool:

        try:
            await self.setup_bucket(bucket_name)
            self.client.remove_object(bucket_name, path)
            return True
        except minio.error.S3Error as e:
            print(f"Error: {e}")
            return False

    async def upload_objects(
        self,
        bucket_name: str,
        s3_path: str,
        path: str,
    ) -> bool:

        try:
            for root, dirs, files in os.walk(path):
                for file in files:
                    local_file = os.path.join(root, file)
                    object_name = os.path.relpath(local_file, path)
                    await self.upload_object(
                        bucket_name,
                        s3_path + "/" + object_name,
                        local_file,
                    )

            return True
        except minio.error.S3Error as e:
            print(f"Error: {e}")
            return False

    async def clean_dir(
        self,
        bucket_name: str,
        path: str | None = None,
    ) -> bool:

        try:
            await self.setup_bucket(bucket_name)
            objects_list = await self.path_objects(bucket_name, path)
            delete_list = [ DeleteObject(name=i) for i in objects_list ]
            if delete_list:
                errors = self.client.remove_objects(bucket_name, delete_list)
                for err in errors:
                    print(err)

            return True
        except minio.error.S3Error as e:
            print(f"Error: {e}")
            return False

    async def delete_objects(
        self,
        bucket_name: str,
        path: str,
    ) -> bool:

        try:
            clean = await self.clean_dir(bucket_name, path)
            if clean:
                clean = await self.delete_object(bucket_name, path)

            return clean
        except minio.error.S3Error as e:
            print(f"Error: {e}")
            return False

    async def stream_file(
        self,
        bucket: str,
        path: str,
        chunk_size=1024 * 1024,
    ):

        session = get_session()
        async with session.create_client(
            "s3",
            endpoint_url=f"http://{self.params.host}",
            aws_access_key_id=self.params.access_key,
            aws_secret_access_key=self.params.secret_key,
            # region_name="us-east-1",
        ) as s3:

            response = await s3.get_object(
                Bucket=bucket,
                Key=path,
            )

            body = response["Body"]

            while True:
                chunk = await body.read(chunk_size)

                if not chunk:
                    break

                yield chunk
